from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from localai_engine.cli import main
from localai_engine.comfyui import ComfyUIError


class CliInterruptionTests(unittest.TestCase):
    def test_ctrl_c_requests_comfyui_interrupt_and_returns_130(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow = Path(tmp) / "workflow.json"
            workflow.write_text(json.dumps({"1": {"class_type": "SaveImage", "inputs": {}}}), encoding="utf-8")
            with patch.object(sys, "argv", ["localai-engine", "generate", "--workflow", str(workflow)]):
                with patch("localai_engine.cli.ComfyUIClient") as client_class:
                    client = client_class.return_value
                    client.generate.side_effect = KeyboardInterrupt
                    stderr = io.StringIO()
                    with contextlib.redirect_stderr(stderr):
                        result = main()
        self.assertEqual(result, 130)
        client.interrupt_active.assert_called_once_with()
        self.assertIn("was asked to interrupt", stderr.getvalue())

    def test_ctrl_c_reports_when_comfyui_cannot_be_notified(self):
        with tempfile.TemporaryDirectory() as tmp:
            workflow = Path(tmp) / "workflow.json"
            workflow.write_text(json.dumps({"1": {"class_type": "SaveImage", "inputs": {}}}), encoding="utf-8")
            with patch.object(sys, "argv", ["localai-engine", "generate", "--workflow", str(workflow)]):
                with patch("localai_engine.cli.ComfyUIClient") as client_class:
                    client = client_class.return_value
                    client.generate.side_effect = KeyboardInterrupt
                    client.interrupt_active.side_effect = ComfyUIError("server unavailable")
                    stderr = io.StringIO()
                    with contextlib.redirect_stderr(stderr):
                        result = main()
        self.assertEqual(result, 130)
        self.assertIn("could not be notified", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
