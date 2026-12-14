from __future__ import annotations

import json
import subprocess
import sys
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

    def test_non_windows_returns_explicit_unavailable_fields(self):
        with patch.object(hardware.platform, "system", return_value="Linux"):
            result = hardware.detect_hardware()
        self.assertEqual(result.operating_system, "Linux")
        self.assertIsNone(result.ram_available_bytes)
        self.assertEqual(result.gpus, ())
        self.assertTrue(result.diagnostics)

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run")
    def test_windows_inventory_parses_gpu_cpu_os_and_ram(self, run, _system):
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
        result = hardware.detect_hardware()
        self.assertEqual(result.gpus[0].vendor, "AMD")
        self.assertEqual(result.gpus[0].vendor_id, "1002")
        self.assertEqual(result.gpus[0].name, "AMD Radeon RX 6650 XT")
        self.assertIsNone(result.gpus[0].dedicated_memory_bytes)
        self.assertEqual(result.cpu_cores, 6)
        self.assertEqual(result.cpu_logical_processors, 12)
        self.assertEqual(result.ram_available_bytes, 17179869184)
        self.assertTrue(any("not reliable" in item for item in result.diagnostics))

    @patch.object(hardware.platform, "system", return_value="Windows")
    @patch.object(hardware.subprocess, "run", side_effect=FileNotFoundError("powershell.exe missing"))
    def test_missing_powershell_returns_partial_result(self, _run, _system):
        result = hardware.detect_hardware()
        self.assertEqual(result.operating_system, "Windows")
        self.assertIsNone(result.cpu_name)
        self.assertTrue(result.diagnostics)

    def test_to_dict_is_json_serializable(self):
        result = hardware.HardwareInfo("Windows", None, None, None, None, None, None, None, ())
        self.assertIsNone(result.to_dict()["ram_total_bytes"])
        json.dumps(result.to_dict())

    def test_hardware_cli_emits_json_without_comfyui_connection(self):
        from localai_engine import cli

        expected = hardware.HardwareInfo("Windows", "10.0", "26100", None, None, None, None, None, ())
        output = StringIO()
        with patch.object(sys, "argv", ["localai-engine", "hardware"]), \
             patch.object(cli, "detect_hardware", return_value=expected), \
             redirect_stdout(output):
            self.assertEqual(cli.main(), 0)
        self.assertEqual(json.loads(output.getvalue())["operating_system"], "Windows")


if __name__ == "__main__":
    unittest.main()
