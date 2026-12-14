from __future__ import annotations

import json
import subprocess
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import patch

from localai_engine import hardware


class HardwareDetectionTests(unittest.TestCase):
    def test_vendor_is_identified_from_pnp_vendor_id(self):
        self.assertEqual(hardware._vendor_from_pnp_id("PCI\\VEN_1002&DEV_73FF", None), "AMD")
        self.assertEqual(hardware._vendor_from_pnp_id("PCI\\VEN_10DE&DEV_1234", None), "NVIDIA")
        self.assertEqual(hardware._vendor_from_pnp_id("PCI\\VEN_8086&DEV_1234", None), "Intel")
        self.assertIsNone(hardware._vendor_from_pnp_id(None, None))

    def test_dxgi_memory_requires_exact_pci_vendor_and_device_match(self):
        adapters = [{
            "name": "AMD Radeon RX 6650 XT",
            "vendor_id": "1002",
            "device_id": "73FF",
            "dedicated_memory_bytes": 8589934592,
        }]
        self.assertEqual(
            hardware._match_dxgi_memory("PCI\\VEN_1002&DEV_73FF", adapters),
            (8589934592, "DXGI_IDXGIAdapter1.GetDesc1", "AMD Radeon RX 6650 XT"),
        )
        self.assertEqual(hardware._match_dxgi_memory("PCI\\VEN_1002&DEV_73FE", adapters), (None, None, None))
        self.assertEqual(hardware._match_dxgi_memory(None, adapters), (None, None, None))

    def test_dxgi_matching_is_case_insensitive_and_handles_multiple_adapters(self):
        adapters = [
            {"name": "NVIDIA adapter", "vendor_id": "10DE", "device_id": "2684", "dedicated_memory_bytes": 17179869184},
            {"name": "AMD RX 6650 XT", "vendor_id": "1002", "device_id": "73FF", "dedicated_memory_bytes": 8589934592},
        ]
        self.assertEqual(
            hardware._match_dxgi_memory("PCI\\\\VEN_1002&DEV_73ff", adapters),
            (8589934592, "DXGI_IDXGIAdapter1.GetDesc1", "AMD RX 6650 XT"),
        )

    def test_dxgi_duplicate_pci_matches_with_conflicting_capacity_are_rejected(self):
        adapters = [
            {"name": "AMD adapter A", "vendor_id": "1002", "device_id": "73FF", "dedicated_memory_bytes": 8589934592},
            {"name": "AMD adapter B", "vendor_id": "1002", "device_id": "73FF", "dedicated_memory_bytes": 4294967296},
        ]
        self.assertEqual(
            hardware._match_dxgi_memory("PCI\\\\VEN_1002&DEV_73FF", adapters),
            (None, None, None),
        )

    def test_backend_report_separates_detection_prerequisites_and_validation(self):
        with patch.object(hardware, "_find_spec", side_effect=lambda name: name == "torch_directml"), \\
             patch.object(hardware, "_find_library", return_value=False):
            backends = hardware.detect_backend_candidates()
        by_name = {item.name: item for item in backends}
        directml = by_name["directml"]
        self.assertEqual(directml.detection_status, "detected_unvalidated")
        self.assertEqual(directml.availability_status, "prerequisites_detected")
        self.assertTrue(directml.experimental)
        self.assertFalse(directml.runtime_initialized)
        self.assertFalse(directml.inference_validated)
        self.assertEqual(by_name["vulkan"].availability_status, "prerequisites_missing")

    def test_non_windows_returns_explicit_unavailable_fields(self):
        with patch.object(hardware.platform, "system", return_value="Linux"), \
             patch.object(hardware, "detect_backend_candidates", return_value=()):
            result = hardware.detect_hardware()
        self.assertEqual(result.operating_system, "Linux")
        self.assertIsNone(result.ram_available_bytes)
        self.assertEqual(result.gpus, ())
        self.assertTrue(result.diagnostics)

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    @patch.object(hardware, "_query_dxgi_adapters")
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_windows_inventory_parses_gpu_cpu_os_ram_and_dxgi_vram(self, _backends, dxgi, run, _system):
        payload = {
            "gpus": [{
                "name": "AMD Radeon RX 6650 XT",
                "compatibility": "Advanced Micro Devices, Inc.",
                "pnp_id": "PCI\\VEN_1002&DEV_73FF",
                "adapter_ram": 4293918720,
                "driver_version": "32.0.12033.1030",
            }],
            "cpu_name": "AMD Ryzen 5 5600 6-Core Processor",
            "cpu_cores": 6,
            "cpu_logical_processors": 12,
            "os_name": "Microsoft Windows 11 Pro",
            "os_version": "10.0.26100",
            "os_build": "26100",
            "ram_total_bytes": 34359738368,
            "ram_available_bytes": 17179869184,
        }
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        dxgi.return_value = [{
            "name": "AMD Radeon RX 6650 XT",
            "vendor_id": "1002",
            "device_id": "73FF",
            "dedicated_memory_bytes": 8589934592,
        }]
        result = hardware.detect_hardware()
        self.assertEqual(result.gpus[0].vendor, "AMD")
        self.assertEqual(result.gpus[0].vendor_id, "1002")
        self.assertEqual(result.gpus[0].device_id, "73FF")
        self.assertEqual(result.gpus[0].dedicated_memory_bytes, 8589934592)
        self.assertEqual(result.gpus[0].memory_source, "DXGI_IDXGIAdapter1.GetDesc1")
        self.assertEqual(result.gpus[0].driver_version, "32.0.12033.1030")
        self.assertEqual(result.cpu_cores, 6)
        self.assertEqual(result.cpu_logical_processors, 12)
        self.assertEqual(result.ram_available_bytes, 17179869184)
        self.assertTrue(any("Legacy AdapterRAM" in item for item in result.diagnostics))

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    @patch.object(hardware, "_query_dxgi_adapters", return_value=[])
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_missing_dxgi_memory_is_null_and_diagnostic(self, _backends, _dxgi, run, _system):
        payload = {"gpus": [{"name": "Unknown GPU", "pnp_id": None}], "ram_total_bytes": 0}
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        result = hardware.detect_hardware()
        self.assertIsNone(result.gpus[0].dedicated_memory_bytes)
        self.assertIsNone(result.ram_total_bytes)
        self.assertTrue(any("unavailable from DXGI" in item for item in result.diagnostics))

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run", side_effect=FileNotFoundError("powershell.exe missing"))
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_missing_powershell_returns_partial_result(self, _backends, _run, _system):
        result = hardware.detect_hardware()
        self.assertEqual(result.operating_system, "Windows")
        self.assertIsNone(result.cpu_name)
        self.assertTrue(result.diagnostics)

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    @patch.object(hardware, "_query_dxgi_adapters")
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_multiple_gpus_keep_their_own_exact_pci_memory_match(self, _backends, dxgi, run, _system):
        payload = {
            "gpus": [
                {"name": "AMD RX 6650 XT", "pnp_id": "PCI\\\\VEN_1002&DEV_73FF"},
                {"name": "NVIDIA RTX", "pnp_id": "PCI\\\\VEN_10DE&DEV_2684"},
            ]
        }
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        dxgi.return_value = [
            {"name": "NVIDIA RTX", "vendor_id": "10DE", "device_id": "2684", "dedicated_memory_bytes": 17179869184},
            {"name": "AMD RX 6650 XT", "vendor_id": "1002", "device_id": "73FF", "dedicated_memory_bytes": 8589934592},
        ]
        result = hardware.detect_hardware()
        self.assertEqual([gpu.dedicated_memory_bytes for gpu in result.gpus], [8589934592, 17179869184])

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    @patch.object(hardware, "_query_dxgi_adapters", side_effect=ValueError("invalid DXGI response"))
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_unexpected_dxgi_value_error_is_non_fatal(self, _backends, _dxgi, run, _system):
        payload = {"gpus": [{"name": "AMD adapter", "pnp_id": "PCI\\\\VEN_1002&DEV_73FF"}]}
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        result = hardware.detect_hardware()
        self.assertIsNone(result.gpus[0].dedicated_memory_bytes)
        self.assertTrue(any("invalid DXGI response" in item for item in result.diagnostics))

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    @patch.object(hardware, "_query_dxgi_adapters", return_value=[])
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_malformed_cim_gpu_collection_returns_diagnostic(self, _backends, _dxgi, run, _system):
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps({"gpus": "not-an-array"}), "")
        result = hardware.detect_hardware()
        self.assertEqual(result.gpus, ())
        self.assertTrue(any("invalid display-adapter list" in item for item in result.diagnostics))

    def test_backend_detection_never_claims_inference_validation(self):
        with patch.object(hardware, "_find_spec", side_effect=lambda name: name in {"torch", "torch_directml", "vulkan"}), \
             patch.object(hardware, "_find_library", side_effect=lambda name: name == "vulkan-1"):
            backends = hardware.detect_backend_candidates()
        by_name = {item.name: item for item in backends}
        self.assertEqual(by_name["directml"].detection_status, "detected_unvalidated")
        self.assertEqual(by_name["vulkan"].detection_status, "detected_unvalidated")
        self.assertTrue(by_name["rocm_hip"].python_package_detected)
        self.assertTrue(all(not item.inference_validated for item in backends))

    def test_backend_detection_reports_missing_dependencies(self):
        with patch.object(hardware, "_find_spec", return_value=False), \
             patch.object(hardware, "_find_library", return_value=False):
            backends = hardware.detect_backend_candidates()
        self.assertEqual({item.detection_status for item in backends}, {"package_missing", "not_detected", "framework_missing"})


    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    @patch.object(hardware, "_query_dxgi_adapters", side_effect=OSError("DXGI unavailable"))
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_dxgi_failure_keeps_vram_unknown(self, _backends, _dxgi, run, _system):
        payload = {"gpus": [{"name": "AMD adapter", "pnp_id": "PCI\\\\VEN_1002&DEV_73FF"}]}
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps(payload), "")
        result = hardware.detect_hardware()
        self.assertIsNone(result.gpus[0].dedicated_memory_bytes)
        self.assertTrue(any("DXGI unavailable" in item for item in result.diagnostics))

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    @patch.object(hardware, "_query_dxgi_adapters", return_value=[])
    @patch.object(hardware, "detect_backend_candidates", return_value=())
    def test_no_gpu_returned_by_cim_is_reported(self, _backends, _dxgi, run, _system):
        run.return_value = subprocess.CompletedProcess([], 0, json.dumps({"gpus": []}), "")
        result = hardware.detect_hardware()
        self.assertEqual(result.gpus, ())
        self.assertTrue(any("did not return any display adapters" in item for item in result.diagnostics))

    def test_to_dict_is_json_serializable_and_keeps_unavailable_values_null(self):
        result = hardware.HardwareInfo("Windows", None, None, None, None, None, None, None, ())
        payload = result.to_dict()
        self.assertIsNone(payload["ram_total_bytes"])
        self.assertEqual(payload["backends"], [])
        json.dumps(payload)

    def test_hardware_cli_emits_json_without_comfyui_connection(self):
        from localai_engine import hardware_cli

        expected = hardware.HardwareInfo("Windows", "10.0", "26100", None, None, None, None, None, ())
        output = StringIO()
        with patch.object(hardware_cli, "detect_hardware", return_value=expected), redirect_stdout(output):
            self.assertEqual(hardware_cli.main(), 0)
        self.assertEqual(json.loads(output.getvalue())["operating_system"], "Windows")


if __name__ == "__main__":
    unittest.main()
