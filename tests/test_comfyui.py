from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from typing import Any, Mapping
from urllib.request import Request

from localai_engine.comfyui import ComfyUIClient, ComfyUIError, _NoRedirectHandler


class FakeComfyUIClient(ComfyUIClient):
    def __init__(self, responses: list[Any]):
        super().__init__()
        self.responses = iter(responses)
        self.calls: list[tuple[str, str, Mapping[str, Any] | None]] = []

    def _request(self, method: str, path: str, *, payload=None, query=None, expect_json=True):
        self.calls.append((method, path, payload))
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return response


class ComfyUIClientTests(unittest.TestCase):
    def test_only_loopback_servers_are_allowed(self):
        for url in ("https://example.com:8188", "http://192.168.1.10:8188", "ftp://127.0.0.1"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                ComfyUIClient(url)

    def test_redirect_handler_refuses_redirects(self):
        handler = _NoRedirectHandler()
        request = Request("http://127.0.0.1:8188/system_stats")
        redirected = handler.redirect_request(
            request, None, 302, "Found", {}, "https://example.com/collect"
        )
        self.assertIsNone(redirected)

    def test_client_installs_redirect_blocker(self):
        client = ComfyUIClient()
        self.assertTrue(any(isinstance(handler, _NoRedirectHandler) for handler in client._opener.handlers))

    def test_submit_prompt_sends_workflow_and_returns_id(self):
        client = FakeComfyUIClient([{"prompt_id": "job-123", "number": 1}])
        prompt_id = client.submit_prompt({"1": {"class_type": "SaveImage", "inputs": {}}}, "client-1")
        self.assertEqual(prompt_id, "job-123")
        self.assertEqual(client.calls[0][1], "/prompt")
        self.assertEqual(client.calls[0][2]["client_id"], "client-1")
        self.assertIn("prompt", client.calls[0][2])

    def test_workflow_validation_errors_are_not_silenced(self):
        client = FakeComfyUIClient([{"error": {"message": "invalid graph"}}])
        with self.assertRaises(ComfyUIError):
            client.submit_prompt({"1": {}})

    def test_wait_for_completion_returns_completed_entry(self):
        entry = {"status": {"completed": True, "status_str": "success"}, "outputs": {"9": {"images": []}}}
        client = FakeComfyUIClient([{"job-123": entry}])
        self.assertEqual(client.wait_for_completion("job-123", poll_interval=0.001), entry)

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

    def test_empty_workflow_is_rejected(self):
        with self.assertRaises(ValueError):
            ComfyUIClient().submit_prompt({})


if __name__ == "__main__":
    unittest.main()
