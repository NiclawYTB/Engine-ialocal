"""Best-effort, read-only hardware inventory for the local machine.

Windows inventory uses built-in PowerShell/CIM only. Missing fields are kept as
None with a diagnostic; this module never infers inference-backend support.
"""

from __future__ import annotations

import json
import platform
import re
import subprocess
from dataclasses import asdict, dataclass
from typing import Any


@dataclass(frozen=True)
class GPUInfo:
    name: str
    vendor: str | None = None
    vendor_id: str | None = None
    dedicated_memory_bytes: int | None = None
    memory_source: str | None = None
    driver_version: str | None = None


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

    def to_dict(self) -> dict[str, Any]:
        """Return JSON-ready data while preserving unavailable values as null."""
        result = asdict(self)
        result["gpus"] = [asdict(gpu) for gpu in self.gpus]
        result["diagnostics"] = list(self.diagnostics)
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
        except (json.JSONDecodeError, ValueError) as exc:
            data = {}
            diagnostics.append(f"Could not parse Windows hardware information: {exc}")

    raw_gpus = data.get("gpus") or []
    if isinstance(raw_gpus, dict):
        raw_gpus = [raw_gpus]
    gpus: list[GPUInfo] = []
    if isinstance(raw_gpus, list):
        for item in raw_gpus:
            if not isinstance(item, dict) or not item.get("name"):
                continue
            pnp_id = item.get("pnp_id")
            compatibility = item.get("compatibility")
            raw_memory = item.get("adapter_ram")
            # Win32_VideoController.AdapterRAM is a legacy 32-bit field and can
            # truncate modern GPUs. Do not expose it as a VRAM capacity figure.
            if raw_memory:
                diagnostics.append(
                    f"Dedicated VRAM for {item['name']} is unavailable: Windows CIM AdapterRAM is not reliable for modern GPUs."
                )
            vendor_match = re.search(r"VEN_([0-9A-Fa-f]{4})", pnp_id or "")
            gpus.append(GPUInfo(
                name=str(item["name"]),
                vendor=_vendor_from_pnp_id(pnp_id, compatibility),
                vendor_id=vendor_match.group(1).upper() if vendor_match else None,
                dedicated_memory_bytes=None,
                memory_source=None,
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
    )


def _positive_int(value: Any) -> int | None:
    try:
        parsed = int(value)
    except (TypeError, ValueError, OverflowError):
        return None
    return parsed if parsed > 0 else None
