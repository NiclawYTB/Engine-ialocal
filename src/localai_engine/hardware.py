"""Best-effort hardware and backend inventory for the local machine.

Windows GPU memory capacity is queried through DXGI when possible. The legacy
Win32_VideoController.AdapterRAM field is never treated as authoritative.
Backend inspection is deliberately non-invasive: packages and loader libraries
are detected without importing runtimes or claiming inference support.
"""

from __future__ import annotations

import ctypes
import ctypes.util
import importlib.util
import json
import platform
import re
import subprocess
import uuid
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class GPUInfo:
    name: str
    vendor: str | None = None
    vendor_id: str | None = None
    device_id: str | None = None
    dedicated_memory_bytes: int | None = None
    memory_source: str | None = None
    driver_version: str | None = None


@dataclass(frozen=True)
class BackendInfo:
    name: str
    detection_status: str
    python_package_detected: bool
    runtime_library_detected: bool | None
    availability_status: str = "not_probed"
    experimental: bool = True
    runtime_initialized: bool = False
    inference_validated: bool = False
    note: str = ""


@dataclass(frozen=True)
class HardwareInfo:
    operating_system: str | None
    os_version: str | None
    os_build: str | None
    cpu_name: str | None
    cpu_cores: int | None
    cpu_logical_processors: int | None
    ram_total_bytes: int | None
    ram_available_bytes: int | None
    gpus: tuple[GPUInfo, ...]
    diagnostics: tuple[str, ...] = ()
    backends: tuple[BackendInfo, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-ready data while preserving unavailable values as null."""
        result = asdict(self)
        result["gpus"] = [asdict(gpu) for gpu in self.gpus]
        result["diagnostics"] = list(self.diagnostics)
        result["backends"] = [asdict(backend) for backend in self.backends]
        return result


def _vendor_from_pnp_id(pnp_id: str | None, compatibility: str | None) -> str | None:
    match = re.search(r"VEN_([0-9A-Fa-f]{4})", pnp_id or "")
    vendor_id = match.group(1).upper() if match else ""
    known = {"1002": "AMD", "10DE": "NVIDIA", "8086": "Intel"}
    if vendor_id in known:
        return known[vendor_id]
    text = (compatibility or "").lower()
    for key, name in (("advanced micro devices", "AMD"), ("amd", "AMD"), ("nvidia", "NVIDIA"), ("intel", "Intel")):
        if key in text:
            return name
    return None


def _find_spec(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ModuleNotFoundError, ValueError):
        return False


def _find_library(name: str) -> bool:
    try:
        return ctypes.util.find_library(name) is not None
    except (OSError, ValueError):
        return False


def detect_backend_candidates() -> tuple[BackendInfo, ...]:
    """Detect local Python packages/loaders only; never initialize inference."""
    torch = _find_spec("torch")
    directml = _find_spec("torch_directml")
    vulkan_binding = _find_spec("vulkan")
    vulkan_loader = _find_library("vulkan-1") if platform.system() == "Windows" else _find_library("vulkan")
    hip_runtime = _find_library("amdhip64")

    def status(package: bool, runtime: bool | None) -> str:
        if package or runtime is True:
            return "detected_unvalidated"
        if runtime is False:
            return "not_detected"
        return "package_missing"

    hip_status = (
        "runtime_detected_unvalidated" if hip_runtime
        else "torch_present_hip_unconfirmed" if torch
        else "not_detected"
    )

    return (
        BackendInfo(
            name="directml",
            detection_status=status(directml, None),
            python_package_detected=directml,
            runtime_library_detected=None,
            availability_status="prerequisites_detected" if directml else "prerequisites_missing",
            experimental=True,
            note="Candidate only: torch-directml package presence is not runtime availability; device initialization and inference are not tested.",
        ),
        BackendInfo(
            name="vulkan",
            detection_status=status(vulkan_binding, vulkan_loader),
            python_package_detected=vulkan_binding,
            runtime_library_detected=vulkan_loader,
            availability_status="prerequisites_detected" if (vulkan_binding or vulkan_loader) else "prerequisites_missing",
            experimental=True,
            note="Experimental candidate only: Python binding and loader presence do not prove a usable compute device or ComfyUI integration.",
        ),
        BackendInfo(
            name="rocm_hip",
            detection_status=hip_status,
            python_package_detected=torch,
            runtime_library_detected=hip_runtime,
            availability_status="prerequisites_detected" if hip_runtime else "prerequisites_missing",
            experimental=True,
            note="Experimental candidate only: PyTorch package and HIP runtime library are prerequisites; inspect torch.version.hip in the actual ComfyUI environment and run inference tests.",
        ),
        BackendInfo(
            name="cpu",
            detection_status="framework_detected_unvalidated" if torch else "framework_missing",
            python_package_detected=torch,
            runtime_library_detected=None,
            availability_status="prerequisites_detected" if torch else "prerequisites_missing",
            experimental=True,
            note="PyTorch package presence does not prove that the ComfyUI environment can load a model or generate an image on CPU.",
        ),
    )


def _query_dxgi_adapters() -> list[dict[str, Any]]:
    """Return adapter identity and dedicated memory from DXGI; Windows only."""
    if platform.system() != "Windows":
        return []

    class GUID(ctypes.Structure):
        _fields_ = [
            ("Data1", ctypes.c_uint32),
            ("Data2", ctypes.c_uint16),
            ("Data3", ctypes.c_uint16),
            ("Data4", ctypes.c_ubyte * 8),
        ]

    class LUID(ctypes.Structure):
        _fields_ = [("LowPart", ctypes.c_uint32), ("HighPart", ctypes.c_int32)]

    class DXGI_ADAPTER_DESC1(ctypes.Structure):
        _fields_ = [
            ("Description", ctypes.c_wchar * 128),
            ("VendorId", ctypes.c_uint),
            ("DeviceId", ctypes.c_uint),
            ("SubSysId", ctypes.c_uint),
            ("Revision", ctypes.c_uint),
            ("DedicatedVideoMemory", ctypes.c_size_t),
            ("DedicatedSystemMemory", ctypes.c_size_t),
            ("SharedSystemMemory", ctypes.c_size_t),
            ("AdapterLuid", LUID),
            ("Flags", ctypes.c_uint),
        ]

    def method(pointer: ctypes.c_void_p, index: int, restype: Any, *argtypes: Any):
        vtable = ctypes.cast(pointer, ctypes.POINTER(ctypes.POINTER(ctypes.c_void_p))).contents
        return ctypes.WINFUNCTYPE(restype, ctypes.c_void_p, *argtypes)(vtable[index])

    dxgi = ctypes.WinDLL("dxgi.dll")
    factory = ctypes.c_void_p()
    iid = GUID.from_buffer_copy(uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le)
    create_factory = dxgi.CreateDXGIFactory1
    create_factory.argtypes = [ctypes.POINTER(GUID), ctypes.POINTER(ctypes.c_void_p)]
    create_factory.restype = ctypes.c_long
    hr = create_factory(ctypes.byref(iid), ctypes.byref(factory))
    if hr < 0 or not factory:
        raise OSError(f"CreateDXGIFactory1 failed with HRESULT 0x{hr & 0xFFFFFFFF:08X}")

    results: list[dict[str, Any]] = []
    release_factory = method(factory, 2, ctypes.c_ulong)
    try:
        enum_adapters = method(factory, 12, ctypes.c_long, ctypes.c_uint, ctypes.POINTER(ctypes.c_void_p))
        for index in range(32):
            adapter = ctypes.c_void_p()
            hr = enum_adapters(factory, index, ctypes.byref(adapter))
            if hr == -2005270526:  # DXGI_ERROR_NOT_FOUND (0x887A0002 as signed HRESULT)
                break
            if hr < 0:
                raise OSError(f"IDXGIFactory1.EnumAdapters1 failed with HRESULT 0x{hr & 0xFFFFFFFF:08X}")
            if not adapter:
                continue
            try:
                desc = DXGI_ADAPTER_DESC1()
                get_desc = method(adapter, 10, ctypes.c_long, ctypes.POINTER(DXGI_ADAPTER_DESC1))
                hr = get_desc(adapter, ctypes.byref(desc))
                if hr < 0:
                    continue
                # DXGI_ADAPTER_FLAG_SOFTWARE = 2.
                if desc.Flags & 2:
                    continue
                results.append({
                    "name": desc.Description,
                    "vendor_id": f"{desc.VendorId:04X}",
                    "device_id": f"{desc.DeviceId:04X}",
                    "dedicated_memory_bytes": int(desc.DedicatedVideoMemory),
                })
            finally:
                method(adapter, 2, ctypes.c_ulong)(adapter)
    finally:
        release_factory(factory)
    return results


def _match_dxgi_memory(pnp_id: str | None, adapters: list[dict[str, Any]]) -> tuple[int | None, str | None, str | None]:
    vendor = re.search(r"VEN_([0-9A-Fa-f]{4})", pnp_id or "")
    device = re.search(r"DEV_([0-9A-Fa-f]{4})", pnp_id or "")
    if not vendor or not device:
        return None, None, None
    matches = [
        adapter
        for adapter in adapters
        if str(adapter.get("vendor_id", "")).upper() == vendor.group(1).upper()
        and str(adapter.get("device_id", "")).upper() == device.group(1).upper()
    ]
    capacities = {
        memory
        for adapter in matches
        if (memory := _positive_int(adapter.get("dedicated_memory_bytes"))) is not None
    }
    # Identical PCI IDs can occur more than once (for example, two identical
    # cards). A single consistent capacity is safe; conflicting values are not.
    if len(capacities) != 1:
        return None, None, None
    memory = capacities.pop()
    names = {str(item.get("name") or "") for item in matches if item.get("name")}
    name = next(iter(names)) if len(names) == 1 else None
    return memory, "DXGI_IDXGIAdapter1.GetDesc1", name or None


_POWERSHELL_SCRIPT = r'''
$ErrorActionPreference = 'Stop'
$gpu = @(Get-CimInstance Win32_VideoController | ForEach-Object {
  [pscustomobject]@{
    name = $_.Name
    compatibility = $_.AdapterCompatibility
    pnp_id = $_.PNPDeviceID
    adapter_ram = $_.AdapterRAM
    driver_version = $_.DriverVersion
  }
})
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1 Name, NumberOfCores, NumberOfLogicalProcessors
$os = Get-CimInstance Win32_OperatingSystem
[pscustomobject]@{
  gpus = $gpu
  cpu_name = $cpu.Name
  cpu_cores = $cpu.NumberOfCores
  cpu_logical_processors = $cpu.NumberOfLogicalProcessors
  os_name = $os.Caption
  os_version = $os.Version
  os_build = $os.BuildNumber
  ram_total_bytes = [int64]$os.TotalVisibleMemorySize * 1024
  ram_available_bytes = [int64]$os.FreePhysicalMemory * 1024
} | ConvertTo-Json -Depth 5 -Compress
'''


def detect_hardware(*, timeout: float = 12.0) -> HardwareInfo:
    """Collect a best-effort inventory. Never raises for unavailable OS tools."""
    backends = detect_backend_candidates()
    if platform.system() != "Windows":
        return HardwareInfo(
            operating_system=platform.system() or None,
            os_version=platform.version() or None,
            os_build=None,
            cpu_name=platform.processor() or None,
            cpu_cores=None,
            cpu_logical_processors=None,
            ram_total_bytes=None,
            ram_available_bytes=None,
            gpus=(),
            diagnostics=("Detailed hardware inventory is currently implemented for Windows only.",),
            backends=backends,
        )

    diagnostics: list[str] = []
    try:
        completed = subprocess.run(
            ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", _POWERSHELL_SCRIPT],
            check=False,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return HardwareInfo(
            operating_system="Windows",
            os_version=None,
            os_build=None,
            cpu_name=None,
            cpu_cores=None,
            cpu_logical_processors=None,
            ram_total_bytes=None,
            ram_available_bytes=None,
            gpus=(),
            diagnostics=(f"Windows hardware query unavailable: {exc}",),
            backends=backends,
        )

    if completed.returncode != 0:
        detail = (completed.stderr or completed.stdout).strip()[:500]
        diagnostics.append(f"Windows hardware query failed (exit {completed.returncode}): {detail or 'no details'}")
        data: dict[str, Any] = {}
    else:
        try:
            data = json.loads(completed.stdout)
            if not isinstance(data, dict):
                raise ValueError("PowerShell returned a non-object JSON value")
        except (json.JSONDecodeError, ValueError, TypeError) as exc:
            data = {}
            diagnostics.append(f"Could not parse Windows hardware information: {exc}")

    try:
        dxgi_adapters = _query_dxgi_adapters()
    except (OSError, AttributeError, ctypes.ArgumentError, ValueError, TypeError) as exc:
        dxgi_adapters = []
        diagnostics.append(f"Dedicated GPU memory query via DXGI unavailable: {exc}")

    raw_gpus = data.get("gpus") or []
    if isinstance(raw_gpus, dict):
        raw_gpus = [raw_gpus]
    elif not isinstance(raw_gpus, list):
        diagnostics.append("Windows CIM returned an invalid display-adapter list.")
        raw_gpus = []
    gpus: list[GPUInfo] = []
    if not raw_gpus:
        diagnostics.append("Windows CIM did not return any display adapters.")
    if isinstance(raw_gpus, list):
        for item in raw_gpus:
            if not isinstance(item, dict) or not item.get("name"):
                continue
            pnp_id = item.get("pnp_id")
            compatibility = item.get("compatibility")
            raw_memory = item.get("adapter_ram")
            if raw_memory:
                diagnostics.append(
                    f"Legacy AdapterRAM value for {item['name']} ignored; it is not reliable for modern GPUs."
                )
            memory, memory_source, dxgi_name = _match_dxgi_memory(pnp_id, dxgi_adapters)
            if memory is None:
                diagnostics.append(f"Dedicated VRAM for {item['name']} is unavailable from DXGI.")
            gpus.append(GPUInfo(
                name=str(item["name"]),
                vendor=_vendor_from_pnp_id(pnp_id, compatibility),
                vendor_id=(re.search(r"VEN_([0-9A-Fa-f]{4})", pnp_id or "") or [None, None])[1],
                device_id=(re.search(r"DEV_([0-9A-Fa-f]{4})", pnp_id or "") or [None, None])[1],
                dedicated_memory_bytes=memory,
                memory_source=memory_source,
                driver_version=str(item["driver_version"]) if item.get("driver_version") else None,
            ))

    return HardwareInfo(
        operating_system=str(data.get("os_name") or "Windows"),
        os_version=str(data["os_version"]) if data.get("os_version") else None,
        os_build=str(data["os_build"]) if data.get("os_build") else None,
        cpu_name=str(data["cpu_name"]) if data.get("cpu_name") else None,
        cpu_cores=_positive_int(data.get("cpu_cores")),
        cpu_logical_processors=_positive_int(data.get("cpu_logical_processors")),
        ram_total_bytes=_positive_int(data.get("ram_total_bytes")),
        ram_available_bytes=_positive_int(data.get("ram_available_bytes")),
        gpus=tuple(gpus),
        diagnostics=tuple(diagnostics),
        backends=backends,
    )


def _positive_int(value: Any) -> int | None:
    if isinstance(value, bool):
        return None
    try:
        parsed = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return parsed if parsed > 0 else None
