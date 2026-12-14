"""Dependency-free client for a ComfyUI server running on this PC."""

from __future__ import annotations

import json
import re
import time
from pathlib import Path
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4


class ComfyUIError(RuntimeError):
    """Raised when the local ComfyUI runtime cannot complete an operation."""


class _NoRedirectHandler(HTTPRedirectHandler):
    """Refuse redirects so local workflows can never be forwarded to another host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class ComfyUIClient:
    """HTTP client for ComfyUI's prompt, history and image routes."""

    def __init__(self, base_url: str = "http://127.0.0.1:8188", timeout: float = 15.0):
        parsed = urlsplit(base_url.rstrip("/"))
        if parsed.scheme not in {"http", "https"}:
            raise ValueError("ComfyUI URL must use http or https.")
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError("ComfyUI URL must not contain credentials, query, or fragment.")
        if parsed.path not in {"", "/"}:
            raise ValueError("ComfyUI URL must be an origin without a path.")
        hostname = (parsed.hostname or "").lower()
        if hostname not in {"127.0.0.1", "localhost", "::1"}:
            raise ValueError("For privacy, LocalAI Engine only connects to a ComfyUI server on this PC.")
        try:
            parsed.port
        except ValueError as exc:
            raise ValueError("ComfyUI URL contains an invalid port.") from exc
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero.")
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _request(
        self,
        method: str,
        path: str,
        *,
        payload: Mapping[str, Any] | None = None,
        query: Mapping[str, str] | None = None,
        expect_json: bool = True,
    ) -> Any:
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{urlencode(query)}"
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Accept": "application/json" if expect_json else "image/*"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        request = Request(url, data=body, headers=headers, method=method)
        try:
            # urllib follows redirects by default. Explicitly disable that behavior:
            # even a loopback server must not be able to forward prompts/workflows.
            opener = build_opener(_NoRedirectHandler())
            with opener.open(request, timeout=self.timeout) as response:
                content = response.read()
        except HTTPError as exc:
            if 300 <= exc.code < 400:
                raise ComfyUIError(
                    "ComfyUI attempted an HTTP redirect. Redirects are disabled to keep all data local."
                ) from exc
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise ComfyUIError(f"ComfyUI returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise ComfyUIError(
                f"Cannot reach ComfyUI at {self.base_url}. Start the local server and check its address. ({exc})"
            ) from exc
        if not expect_json:
            return content
        try:
            return json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ComfyUIError(f"ComfyUI returned invalid JSON for {path}.") from exc

    def system_stats(self) -> dict[str, Any]:
        result = self._request("GET", "/system_stats")
        if not isinstance(result, dict):
            raise ComfyUIError("Unexpected response from ComfyUI /system_stats.")
        return result

    def submit_prompt(self, workflow: Mapping[str, Any], client_id: str | None = None) -> str:
        if not isinstance(workflow, Mapping) or not workflow:
            raise ValueError("Workflow must be a non-empty JSON object in ComfyUI API format.")
        result = self._request(
            "POST",
            "/prompt",
            payload={"prompt": dict(workflow), "client_id": client_id or str(uuid4())},
        )
        if not isinstance(result, dict):
            raise ComfyUIError("Unexpected response when submitting the workflow.")
        if result.get("error"):
            raise ComfyUIError(f"ComfyUI rejected the workflow: {result['error']}")
        node_errors = result.get("node_errors")
        if node_errors:
            raise ComfyUIError(f"ComfyUI reported invalid workflow nodes: {node_errors}")
        prompt_id = result.get("prompt_id")
        if not isinstance(prompt_id, str) or not prompt_id:
            raise ComfyUIError("ComfyUI did not return a prompt_id.")
        return prompt_id

    def get_history(self, prompt_id: str) -> dict[str, Any]:
        result = self._request("GET", f"/history/{prompt_id}")
        if not isinstance(result, dict):
            raise ComfyUIError("Unexpected response from ComfyUI history.")
        return result

    def wait_for_completion(
        self,
        prompt_id: str,
        *,
        poll_interval: float = 1.0,
        timeout: float = 900.0,
    ) -> dict[str, Any]:
        if poll_interval <= 0 or timeout <= 0:
            raise ValueError("poll_interval and timeout must be greater than zero.")
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            history = self.get_history(prompt_id)
            entry = history.get(prompt_id)
            if isinstance(entry, dict):
                status = entry.get("status") or {}
                status_name = str(status.get("status_str", "")).lower()
                if status_name in {"error", "failed"}:
                    raise ComfyUIError(f"ComfyUI workflow {prompt_id} failed: {status.get('messages', status)}")
                if status.get("completed") is True or status_name in {"success", "completed"}:
                    return entry
            time.sleep(min(poll_interval, max(0.0, deadline - time.monotonic())))
        raise ComfyUIError(f"Timed out waiting for ComfyUI workflow {prompt_id} after {timeout:g}s.")

    @staticmethod
    def _image_records(history_entry: Mapping[str, Any]) -> list[tuple[str, dict[str, Any]]]:
        records: list[tuple[str, dict[str, Any]]] = []
        outputs = history_entry.get("outputs") or {}
        if not isinstance(outputs, Mapping):
            return records
        for node_id, output in outputs.items():
            if not isinstance(output, Mapping):
                continue
            images = output.get("images") or []
            if not isinstance(images, list):
                continue
            for image in images:
                if isinstance(image, dict) and isinstance(image.get("filename"), str):
                    records.append((str(node_id), image))
        return records

    def download_images(
        self,
        history_entry: Mapping[str, Any],
        prompt_id: str,
        output_dir: str | Path = "output",
    ) -> list[Path]:
        records = self._image_records(history_entry)
        if not records:
            raise ComfyUIError("The workflow completed but produced no image outputs.")
        destination = Path(output_dir)
        destination.mkdir(parents=True, exist_ok=True)
        safe_prompt_id = re.sub(r"[^a-zA-Z0-9_-]", "_", prompt_id)
        saved: list[Path] = []
        for index, (node_id, metadata) in enumerate(records, start=1):
            filename = Path(metadata["filename"]).name
            if not filename or filename in {".", ".."}:
                filename = "image.png"
            query = {
                "filename": filename,
                "subfolder": str(metadata.get("subfolder") or ""),
                "type": str(metadata.get("type") or "output"),
            }
            content = self._request("GET", "/view", query=query, expect_json=False)
            suffix = Path(filename).suffix or ".png"
            safe_node_id = re.sub(r"[^a-zA-Z0-9_-]", "_", node_id)
            target = destination / f"{safe_prompt_id}_{safe_node_id}_{index}{suffix}"
            target.write_bytes(content)
            saved.append(target)
        return saved

    def generate(
        self,
        workflow: Mapping[str, Any],
        *,
        output_dir: str | Path = "output",
        timeout: float = 900.0,
        poll_interval: float = 1.0,
    ) -> tuple[str, list[Path]]:
        prompt_id = self.submit_prompt(workflow)
        entry = self.wait_for_completion(prompt_id, timeout=timeout, poll_interval=poll_interval)
        return prompt_id, self.download_images(entry, prompt_id, output_dir)
