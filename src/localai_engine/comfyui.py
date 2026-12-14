"""Dependency-free client for a ComfyUI server running on this PC."""

from __future__ import annotations

import json
import math
import os
import re
import tempfile
import time
from pathlib import Path, PureWindowsPath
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
        self._validate_positive_finite(timeout, "timeout")
        self.base_url = base_url.rstrip("/")
        self.timeout = float(timeout)

    @staticmethod
    def _validate_positive_finite(value: float, name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a finite number greater than zero.")
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite number greater than zero.")

    @staticmethod
    def _validate_prompt_id(prompt_id: str) -> str:
        # ComfyUI creates UUID-like IDs. Keep this as one URL path segment:
        # never let a malformed ID add query parameters or extra route segments.
        if not isinstance(prompt_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", prompt_id):
            raise ValueError("prompt_id must contain only letters, numbers, underscores, or hyphens.")
        return prompt_id

    def _request(
        self,
        method: str,
        path: str,
        *,
        payload: Mapping[str, Any] | None = None,
        query: Mapping[str, str] | None = None,
        expect_json: bool = True,
        expected_content_type: str | None = None,
        request_timeout: float | None = None,
    ) -> Any:
        url = f"{self.base_url}{path}"
        if query:
            url = f"{url}?{urlencode(query)}"
        body = None if payload is None else json.dumps(payload).encode("utf-8")
        headers = {"Accept": "application/json" if expect_json else "image/*"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        effective_timeout = self.timeout if request_timeout is None else request_timeout
        self._validate_positive_finite(effective_timeout, "request_timeout")
        request = Request(url, data=body, headers=headers, method=method)
        try:
            # urllib follows redirects by default. Explicitly disable that behavior:
            # even a loopback server must not be able to forward prompts/workflows.
            opener = build_opener(_NoRedirectHandler())
            with opener.open(request, timeout=effective_timeout) as response:
                content = response.read()
                content_type = response.headers.get_content_type() if response.headers else ""
        except HTTPError as exc:
            if 300 <= exc.code < 400:
                raise ComfyUIError(
                    "ComfyUI attempted an HTTP redirect; redirects are disabled to keep all data local."
                ) from exc
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise ComfyUIError(f"ComfyUI returned HTTP {exc.code}: {detail}") from exc
        except (URLError, TimeoutError, OSError) as exc:
            raise ComfyUIError(
                f"Cannot reach ComfyUI at {self.base_url}. Start the local server and check its address. ({exc})"
            ) from exc
        if expect_json and not (
            content_type == "application/json" or content_type.endswith("+json")
        ):
            raise ComfyUIError(
                f"ComfyUI returned an unexpected content type for {path}: "
                f"{content_type or 'missing Content-Type'}."
            )
        if expected_content_type and not content_type.startswith(expected_content_type):
            raise ComfyUIError(
                f"ComfyUI returned an unexpected content type for {path}: "
                f"{content_type or 'missing Content-Type'}."
            )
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
        try:
            return self._validate_prompt_id(prompt_id)
        except ValueError as exc:
            raise ComfyUIError(f"ComfyUI returned an invalid prompt_id: {exc}") from exc

    def get_history(
        self,
        prompt_id: str,
        *,
        request_timeout: float | None = None,
    ) -> dict[str, Any]:
        prompt_id = self._validate_prompt_id(prompt_id)
        if request_timeout is None:
            result = self._request("GET", f"/history/{prompt_id}")
        else:
            result = self._request(
                "GET",
                f"/history/{prompt_id}",
                request_timeout=request_timeout,
            )
        if not isinstance(result, dict):
            raise ComfyUIError("Unexpected response from ComfyUI history.")
        return result

    def interrupt(self) -> None:
        """Interrupt ComfyUI's currently executing prompt.

        ComfyUI's /interrupt endpoint is global; it does not target prompt_id.
        """
        self._request("POST", "/interrupt", expect_json=False)

    def wait_for_completion(
        self,
        prompt_id: str,
        *,
        poll_interval: float = 1.0,
        timeout: float = 900.0,
    ) -> dict[str, Any]:
        prompt_id = self._validate_prompt_id(prompt_id)
        self._validate_positive_finite(poll_interval, "poll_interval")
        self._validate_positive_finite(timeout, "timeout")
        deadline = time.monotonic() + timeout
        while True:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            # Bound a single history request by the remaining wait budget.
            # urllib's timeout is an inactivity timeout, not a strict wall-clock
            # deadline if the server slowly trickles response data.
            history = self.get_history(
                prompt_id,
                request_timeout=min(self.timeout, remaining),
            )
            entry = history.get(prompt_id)
            if isinstance(entry, dict):
                status = entry.get("status", {})
                if status is None:
                    status = {}
                if not isinstance(status, Mapping):
                    raise ComfyUIError(f"ComfyUI returned an invalid status payload for workflow {prompt_id}.")
                status_name = status.get("status_str", "")
                if not isinstance(status_name, str):
                    raise ComfyUIError(f"ComfyUI returned an invalid status string for workflow {prompt_id}.")
                completed = status.get("completed")
                if completed is not None and not isinstance(completed, bool):
                    raise ComfyUIError(f"ComfyUI returned an invalid completion flag for workflow {prompt_id}.")
                status_name = status_name.lower()
                if status_name in {"error", "failed"}:
                    raise ComfyUIError(f"ComfyUI workflow {prompt_id} failed: {status.get('messages', status)}")
                if completed is True or status_name in {"success", "completed"}:
                    return entry
            time.sleep(min(poll_interval, max(0.0, deadline - time.monotonic())))
        raise ComfyUIError(f"Timed out waiting for ComfyUI workflow {prompt_id} after {timeout:g}s.")

    @staticmethod
    def _image_records(history_entry: Mapping[str, Any]) -> list[tuple[str, dict[str, Any]]]:
        records: list[tuple[str, dict[str, Any]]] = []
        outputs = history_entry.get("outputs", {})
        if outputs is None:
            outputs = {}
        if not isinstance(outputs, Mapping):
            raise ComfyUIError("ComfyUI returned invalid workflow outputs.")
        for node_id, output in outputs.items():
            if not isinstance(output, Mapping):
                raise ComfyUIError(f"ComfyUI returned invalid output metadata for node {node_id}.")
            images = output.get("images", [])
            if images is None:
                images = []
            if not isinstance(images, list):
                raise ComfyUIError(f"ComfyUI returned an invalid image list for node {node_id}.")
            for image in images:
                if not isinstance(image, Mapping):
                    raise ComfyUIError(f"ComfyUI returned invalid image metadata for node {node_id}.")
                filename = image.get("filename")
                if not isinstance(filename, str) or not filename.strip():
                    raise ComfyUIError(f"ComfyUI returned an invalid image filename for node {node_id}.")
                records.append((str(node_id), dict(image)))
        return records

    def download_images(
        self,
        history_entry: Mapping[str, Any],
        prompt_id: str,
        output_dir: str | Path = "output",
    ) -> list[Path]:
        prompt_id = self._validate_prompt_id(prompt_id)
        records = self._image_records(history_entry)
        if not records:
            raise ComfyUIError("The workflow completed but produced no image outputs.")
        destination = Path(output_dir)
        destination.mkdir(parents=True, exist_ok=True)
        safe_prompt_id = re.sub(r"[^a-zA-Z0-9_-]", "_", prompt_id)
        saved: list[Path] = []
        for index, (node_id, metadata) in enumerate(records, start=1):
            raw_filename = metadata["filename"]
            filename = Path(PureWindowsPath(raw_filename).name).name
            if not filename or filename in {".", ".."}:
                raise ComfyUIError("ComfyUI returned an invalid image filename.")
            query = {
                "filename": filename,
                "subfolder": str(metadata.get("subfolder") or ""),
                "type": str(metadata.get("type") or "output"),
            }
            content = self._request(
                "GET",
                "/view",
                query=query,
                expect_json=False,
                expected_content_type="image/",
            )
            suffix = Path(filename).suffix or ".png"
            safe_node_id = re.sub(r"[^a-zA-Z0-9_-]", "_", node_id)
            target = destination / f"{safe_prompt_id}_{safe_node_id}_{index}{suffix}"
            temporary_path: Path | None = None
            try:
                with tempfile.NamedTemporaryFile(
                    mode="wb",
                    prefix=f".{target.name}.",
                    suffix=".tmp",
                    dir=destination,
                    delete=False,
                ) as temporary_file:
                    temporary_path = Path(temporary_file.name)
                    temporary_file.write(content)
                    temporary_file.flush()
                    os.fsync(temporary_file.fileno())
                os.replace(temporary_path, target)
            except BaseException:
                if temporary_path is not None:
                    temporary_path.unlink(missing_ok=True)
                raise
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
