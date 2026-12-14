from __future__ import annotations

import json
import math
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
from threading import Barrier, Lock, Thread
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import parse_qs, urlsplit
from unittest.mock import patch

from localai_engine.comfyui import ComfyUIClient, ComfyUIError


PNG_BYTES = b"\x89PNG\r\n\x1a\n" + b"test-image-payload"


class FakeComfyUIClient(ComfyUIClient):
    def __init__(self, responses: list[Any]):
        super().__init__()
        self.responses = iter(responses)
        self.calls: list[tuple[str, str, Mapping[str, Any] | None, bool]] = []

    def _request(
        self,
        method: str,
        path: str,
        *,
        payload=None,
        query=None,
        expect_json=True,
        expected_content_type=None,
        request_timeout=None,
    ):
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

    def test_history_rejects_malformed_status_payloads(self):
        for status in ("success", {"status_str": 7}, {"completed": "yes"}):
            with self.subTest(status=status):
                client = FakeComfyUIClient([{"job-123": {"status": status}}])
                with self.assertRaises(ComfyUIError):
                    client.wait_for_completion("job-123", timeout=0.01, poll_interval=0.001)

    def test_image_metadata_rejects_malformed_output_shapes(self):
        for entry in (
            {"outputs": []},
            {"outputs": {"9": {"images": "result.png"}}},
            {"outputs": {"9": {"images": ["result.png"]}}},
            {"outputs": {"9": {"images": [{"filename": ""}]}}},
        ):
            with self.subTest(entry=entry), self.assertRaises(ComfyUIError):
                ComfyUIClient._image_records(entry)

    def test_http_json_and_image_content_types_are_validated(self):
        class ResponseHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/wrong-type":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/plain")
                    body = b'{"ok": true}'
                elif self.path == "/bad-json":
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    body = b'{"broken":'
                elif self.path == "/invalid-image":
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    body = b"not-an-image"
                else:
                    self.send_response(200)
                    self.send_header("Content-Type", "text/plain")
                    body = b"not-an-image"
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), ResponseHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            client = ComfyUIClient(f"http://127.0.0.1:{server.server_port}")
            with self.assertRaisesRegex(ComfyUIError, "unexpected content type"):
                client.system_stats()
            with self.assertRaisesRegex(ComfyUIError, "invalid JSON"):
                client._request("GET", "/bad-json")
            with self.assertRaisesRegex(ComfyUIError, "invalid image data"):
                client._request("GET", "/invalid-image", expect_json=False, expected_content_type="image/")
            entry = {"outputs": {"9": {"images": [{"filename": "result.png"}]}}}
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaisesRegex(ComfyUIError, "unexpected content type"):
                    client.download_images(entry, "job-123", tmp)
                self.assertEqual(list(Path(tmp).iterdir()), [])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_network_and_http_errors_are_reported_without_retrying(self):
        client = ComfyUIClient()
        with patch("localai_engine.comfyui.build_opener") as build_opener:
            opener = build_opener.return_value
            opener.open.side_effect = URLError("connection refused")
            with self.assertRaisesRegex(ComfyUIError, "Cannot reach ComfyUI"):
                client.submit_prompt({"1": {"class_type": "SaveImage", "inputs": {}}})
            self.assertEqual(opener.open.call_count, 1)

        http_error = HTTPError(
            "http://127.0.0.1:8188/system_stats",
            503,
            "Service unavailable",
            hdrs=None,
            fp=BytesIO(b"temporary server failure"),
        )
        with patch("localai_engine.comfyui.build_opener") as build_opener:
            build_opener.return_value.open.side_effect = http_error
            with self.assertRaisesRegex(ComfyUIError, "HTTP 503"):
                client.system_stats()

    def test_generation_deadline_caps_in_flight_history_request_timeout(self):
        client = ComfyUIClient(timeout=10)
        with patch("localai_engine.comfyui.time.monotonic", side_effect=[10.0, 10.025]):
            with patch("localai_engine.comfyui.build_opener") as build_opener:
                opener = build_opener.return_value
                opener.open.side_effect = TimeoutError("request timed out")
                with self.assertRaisesRegex(ComfyUIError, "Cannot reach ComfyUI"):
                    client.wait_for_completion("prompt-123", timeout=0.1)
        self.assertAlmostEqual(opener.open.call_args.kwargs["timeout"], 0.075)

    def test_http_redirects_are_rejected_without_contacting_target(self):
        target_hits: list[str] = []

        class TargetHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                target_hits.append(self.path)
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b'{"should": "not be reached"}')

            def log_message(self, format, *args):
                pass

        target_server = ThreadingHTTPServer(("127.0.0.1", 0), TargetHandler)
        target_thread = Thread(target=target_server.serve_forever, daemon=True)
        target_thread.start()

        class RedirectHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{target_server.server_port}/collect")
                self.end_headers()

            def log_message(self, format, *args):
                pass

        redirect_server = ThreadingHTTPServer(("127.0.0.1", 0), RedirectHandler)
        redirect_thread = Thread(target=redirect_server.serve_forever, daemon=True)
        redirect_thread.start()
        try:
            client = ComfyUIClient(f"http://127.0.0.1:{redirect_server.server_port}")
            with self.assertRaisesRegex(ComfyUIError, "redirects are disabled"):
                client.system_stats()
            self.assertEqual(target_hits, [])
        finally:
            redirect_server.shutdown()
            redirect_server.server_close()
            redirect_thread.join(timeout=2)
            target_server.shutdown()
            target_server.server_close()
            target_thread.join(timeout=2)

    def test_post_redirects_never_forward_workflow_to_target(self):
        workflow = {"1": {"class_type": "SaveImage", "inputs": {"filename_prefix": "private-workflow"}}}
        for redirect_code in (307, 308):
            target_posts: list[tuple[str, bytes]] = []

            class TargetHandler(BaseHTTPRequestHandler):
                def do_POST(self):
                    body = self.rfile.read(int(self.headers.get("Content-Length", "0")))
                    target_posts.append((self.path, body))
                    self.send_response(200)
                    self.end_headers()

                def log_message(self, format, *args):
                    pass

            target_server = ThreadingHTTPServer(("127.0.0.1", 0), TargetHandler)
            target_thread = Thread(target=target_server.serve_forever, daemon=True)
            target_thread.start()

            class RedirectHandler(BaseHTTPRequestHandler):
                def do_POST(self):
                    self.send_response(redirect_code)
                    self.send_header("Location", f"http://127.0.0.1:{target_server.server_port}/collect-workflow")
                    self.end_headers()

                def log_message(self, format, *args):
                    pass

            redirect_server = ThreadingHTTPServer(("127.0.0.1", 0), RedirectHandler)
            redirect_thread = Thread(target=redirect_server.serve_forever, daemon=True)
            redirect_thread.start()
            try:
                client = ComfyUIClient(f"http://127.0.0.1:{redirect_server.server_port}")
                with self.subTest(redirect_code=redirect_code):
                    with self.assertRaisesRegex(ComfyUIError, "redirects are disabled"):
                        client.submit_prompt(workflow, "client-test")
                    self.assertEqual(target_posts, [])
            finally:
                redirect_server.shutdown()
                redirect_server.server_close()
                redirect_thread.join(timeout=2)
                target_server.shutdown()
                target_server.server_close()
                target_thread.join(timeout=2)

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

    def test_missing_image_is_reported_as_an_http_error(self):
        class MissingImageHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                self.send_error(404, "image not found")

            def log_message(self, format, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), MissingImageHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            client = ComfyUIClient(f"http://127.0.0.1:{server.server_port}")
            entry = {"outputs": {"9": {"images": [{"filename": "missing.png"}]}}}
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaisesRegex(ComfyUIError, "HTTP 404"):
                    client.download_images(entry, "job-123", tmp)
                self.assertEqual(list(Path(tmp).iterdir()), [])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_downloads_image_to_requested_directory(self):
        client = FakeComfyUIClient([PNG_BYTES])
        entry = {"outputs": {"9": {"images": [{"filename": "result.png", "subfolder": "", "type": "output"}]}}}
        with tempfile.TemporaryDirectory() as tmp:
            files = client.download_images(entry, "job-123", tmp)
            self.assertEqual(len(files), 1)
            self.assertEqual(files[0].read_bytes(), PNG_BYTES)
            self.assertEqual(files[0].parent, Path(tmp))

    def test_failed_atomic_replace_cleans_temporary_file(self):
        client = FakeComfyUIClient([PNG_BYTES])
        entry = {"outputs": {"9": {"images": [{"filename": "result.png"}]}}}
        with tempfile.TemporaryDirectory() as tmp:
            with patch("localai_engine.comfyui.os.fsync", side_effect=OSError("disk error")):
                with self.assertRaisesRegex(OSError, "disk error"):
                    client.download_images(entry, "job-123", tmp)
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_windows_style_filename_is_reduced_to_a_basename(self):
        client = FakeComfyUIClient([PNG_BYTES])
        entry = {"outputs": {"9": {"images": [{"filename": r"..\outside\result.png"}]}}}
        with tempfile.TemporaryDirectory() as tmp:
            files = client.download_images(entry, "job-123", tmp)
            self.assertEqual(files[0].name, "job-123_9_1.png")

    def test_two_generations_on_one_client_keep_prompt_and_image_outputs_isolated(self):
        prompt_barrier = Barrier(2)
        state_lock = Lock()
        images: dict[str, bytes] = {}

        class ConcurrentHandler(BaseHTTPRequestHandler):
            def _send_json(self, payload):
                body = json.dumps(payload).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                if self.path != "/prompt":
                    self.send_error(404)
                    return
                payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", "0"))))
                tag = payload["prompt"]["1"]["inputs"]["tag"]
                prompt_id = f"prompt_{tag}"
                try:
                    prompt_barrier.wait(timeout=5)
                except Exception:
                    self.send_error(503, "concurrent submission barrier failed")
                    return
                with state_lock:
                    images[prompt_id] = PNG_BYTES + tag.encode("ascii")
                self._send_json({"prompt_id": prompt_id})

            def do_GET(self):
                parsed = urlsplit(self.path)
                if parsed.path.startswith("/history/"):
                    prompt_id = parsed.path.rsplit("/", 1)[-1]
                    with state_lock:
                        exists = prompt_id in images
                    if not exists:
                        self.send_error(404)
                        return
                    self._send_json({
                        prompt_id: {
                            "status": {"completed": True, "status_str": "success"},
                            "outputs": {"9": {"images": [{
                                "filename": f"{prompt_id}.png",
                                "subfolder": "",
                                "type": "output",
                            }]}},
                        }
                    })
                    return
                if parsed.path == "/view":
                    filename = parse_qs(parsed.query).get("filename", [""])[0]
                    prompt_id = filename.removesuffix(".png")
                    with state_lock:
                        body = images.get(prompt_id)
                    if body is None:
                        self.send_error(404)
                        return
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                self.send_error(404)

            def log_message(self, format, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), ConcurrentHandler)
        server_thread = Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        try:
            client = ComfyUIClient(f"http://127.0.0.1:{server.server_port}", timeout=2)
            workflows = [
                {"1": {"class_type": "SaveImage", "inputs": {"tag": tag}}}
                for tag in ("alpha", "beta")
            ]
            with tempfile.TemporaryDirectory() as tmp:
                with ThreadPoolExecutor(max_workers=2) as executor:
                    results = list(executor.map(
                        lambda workflow: client.generate(
                            workflow,
                            output_dir=tmp,
                            timeout=1,
                            poll_interval=0.001,
                        ),
                        workflows,
                    ))

                self.assertEqual({prompt_id for prompt_id, _ in results}, {"prompt_alpha", "prompt_beta"})
                output_by_id = {prompt_id: paths[0].read_bytes() for prompt_id, paths in results}
                self.assertEqual(output_by_id, {
                    "prompt_alpha": PNG_BYTES + b"alpha",
                    "prompt_beta": PNG_BYTES + b"beta",
                })
                self.assertEqual(len({paths[0] for _, paths in results}), 2)
        finally:
            server.shutdown()
            server.server_close()
            server_thread.join(timeout=2)

    def test_missing_prompt_id_from_server_is_reported(self):
        client = FakeComfyUIClient([{"number": 1}])
        with self.assertRaisesRegex(ComfyUIError, "did not return a prompt_id"):
            client.submit_prompt({"1": {"class_type": "SaveImage", "inputs": {}}})

    def test_interrupt_active_refuses_ambiguous_concurrent_generations(self):
        client = FakeComfyUIClient([b""])
        client._active_prompt_ids.update({"job-alpha", "job-beta"})
        with self.assertRaisesRegex(ComfyUIError, "multiple generations are active"):
            client.interrupt_active()
        self.assertEqual(client.calls, [])

    def test_interrupt_active_targets_only_single_tracked_generation(self):
        client = FakeComfyUIClient([b""])
        client._active_prompt_ids.add("job-alpha")
        self.assertEqual(client.interrupt_active(), "job-alpha")
        self.assertEqual(client.calls, [("POST", "/interrupt", None, False)])
        self.assertEqual(client._active_prompt_ids, set())

    def test_json_response_size_limit_is_enforced(self):
        class LargeHandler(BaseHTTPRequestHandler):
            def do_GET(self):
                body = b'{"ok": true, "padding": "0123456789"}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, format, *args):
                pass

        server = ThreadingHTTPServer(("127.0.0.1", 0), LargeHandler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            client = ComfyUIClient(f"http://127.0.0.1:{server.server_port}", max_json_response_bytes=12)
            with self.assertRaisesRegex(ComfyUIError, "safety limit"):
                client.system_stats()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_empty_workflow_is_rejected(self):
        with self.assertRaises(ValueError):
            ComfyUIClient().submit_prompt({})


if __name__ == "__main__":
    unittest.main()
