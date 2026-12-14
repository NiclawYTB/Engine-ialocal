from __future__ import annotations

import math
import tempfile
import unittest
from pathlib import Path
from typing import Any, Mapping
from unittest.mock import patch

from localai_engine.comfyui import ComfyUIClient, ComfyUIError


class FakeComfyUIClient(ComfyUIClient):
    def __init__(self, responses: list[Any]):
        super().__init__()
        self.responses = iter(responses)
        self.calls: list[tuple[str, str, Mapping[str, Any] | None, bool]] = []

    def _request(self, method: str, path: str, *, payload=None, query=None, expect_json=True):
        self.calls.append((method, path, payload, expect_json))
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


class ComfyUIClientTests(unittest.TestCase):
    def test_only_loopback_servers_are_allowed(self):
        for url in ("https://example.com:8188", "http://192.168.1.10:8188", "ftp://127.0.0.1"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                ComfyUIClient(url)

    def test_timeout_must_be_finite_and_positive(self):
        for timeout in (0, -1, math.nan, math.inf, -math.inf):
            with self.subTest(timeout=timeout), self.assertRaises(ValueError):
                ComfyUIClient(timeout=timeout)

    def test_submit_prompt_sends_workflow_and_returns_id(self):
        client = FakeComfyUIClient([{"prompt_id": "job-123", "number": 1}])
        prompt_id = client.submit_prompt({"1": {"class_type": "SaveImage", "inputs": {}}}, "client-1")
        self.assertEqual(prompt_id, "job-123")
        self.assertEqual(client.calls[0][1], "/prompt")
        self.assertEqual(client.calls[0][2]["client_id"], "client-1")
        self.assertIn("prompt", client.calls[0][2])

    def test_invalid_prompt_ids_are_rejected_before_request(self):
        client = FakeComfyUIClient([])
        for prompt_id in ("../admin", "job/123", "job?x=1", "job#fragment", "", "contains spaces"):
            with self.subTest(prompt_id=prompt_id), self.assertRaises(ValueError):
                client.get_history(prompt_id)
        self.assertEqual(client.calls, [])

    def test_invalid_prompt_id_from_server_is_reported(self):
        client = FakeComfyUIClient([{"prompt_id": "../other-route"}])
        with self.assertRaisesRegex(ComfyUIError, "invalid prompt_id"):
            client.submit_prompt({"1": {"class_type": "SaveImage", "inputs": {}}})

    def test_workflow_validation_errors_are_not_silenced(self):
        client = FakeComfyUIClient([{"error": {"message": "invalid graph"}}])
        with self.assertRaises(ComfyUIError):
            client.submit_prompt({"1": {}})

    def test_wait_for_completion_returns_completed_entry(self):
        entry = {"status": {"completed": True, "status_str": "success"}, "outputs": {"9": {"images": []}}}
        client = FakeComfyUIClient([{"job-123": entry}])
        self.assertEqual(client.wait_for_completion("job-123", poll_interval=0.001), entry)

    def test_wait_rejects_non_finite_or_non_positive_timing_values(self):
        for value in (0, -1, math.nan, math.inf, -math.inf):
            with self.subTest(value=value), self.assertRaises(ValueError):
                ComfyUIClient().wait_for_completion("job-123", timeout=value)
            with self.subTest(poll_interval=value), self.assertRaises(ValueError):
                ComfyUIClient().wait_for_completion("job-123", poll_interval=value)

    def test_interrupt_calls_comfyui_interrupt_endpoint(self):
        client = FakeComfyUIClient([b""])
        client.interrupt()
        self.assertEqual(client.calls, [("POST", "/interrupt", None, False)])

    def test_image_metadata_is_collected_from_output_nodes(self):
        entry = {"outputs": {"9": {"images": [{"filename": "result.png", "subfolder": "", "type": "output"}]}}}
        self.assertEqual(ComfyUIClient._image_records(entry), [("9", entry["outputs"]["9"]["images"][0])])

    def test_downloads_image_to_requested_directory(self):
        client = FakeComfyUIClient([b"fake-png-data"])
        entry = {"outputs": {"9": {"images": [{"filename": "result.png", "subfolder": "", "type": "output"}]}}}
        with tempfile.TemporaryDirectory() as tmp:
            files = client.download_images(entry, "job-123", tmp)
            self.assertEqual(len(files), 1)
            self.assertEqual(files[0].read_bytes(), b"fake-png-data")
            self.assertEqual(files[0].parent, Path(tmp))

    def test_failed_atomic_replace_cleans_temporary_file(self):
        client = FakeComfyUIClient([b"fake-png-data"])
        entry = {"outputs": {"9": {"images": [{"filename": "result.png"}]}}}
        with tempfile.TemporaryDirectory() as tmp:
            with patch("localai_engine.comfyui.os.replace", side_effect=OSError("disk error")):
                with self.assertRaisesRegex(OSError, "disk error"):
                    client.download_images(entry, "job-123", tmp)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_windows_style_filename_is_reduced_to_a_basename(self):
        client = FakeComfyUIClient([b"image"])
        entry = {"outputs": {"9": {"images": [{"filename": r"..\outside\result.png"}]}}}
        with tempfile.TemporaryDirectory() as tmp:
            files = client.download_images(entry, "job-123", tmp)
            self.assertEqual(files[0].name, "job-123_9_1.png")

    def test_empty_workflow_is_rejected(self):
        with self.assertRaises(ValueError):
            ComfyUIClient().submit_prompt({})


if __name__ == "__main__":
    unittest.main()
