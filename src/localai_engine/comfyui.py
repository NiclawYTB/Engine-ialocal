"""Dependency-free client for a ComfyUI server running on this PC."""

from __future__ import annotations

import json
import logging
import math
import os
import re
import tempfile
import threading
import time
from pathlib import Path, PureWindowsPath
from typing import Any, Mapping
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

logger = logging.getLogger(__name__)

_JSON_RESPONSE_LIMIT = 8 * 1024 * 1024
_IMAGE_RESPONSE_LIMIT = 128 * 1024 * 1024
_IMAGE_SIGNATURES = {
    "image/png": (b"\x89PNG\r\n\x1a\n",),
    "image/jpeg": (b"\xff\xd8\xff",),
    "image/gif": (b"GIF87a", b"GIF89a"),
    "image/webp": (b"RIFF",),
}


class ComfyUIError(RuntimeError):
    """Raised when the local ComfyUI runtime cannot complete an operation."""


class _NoRedirectHandler(HTTPRedirectHandler):
    """Refuse redirects so local workflows can never be forwarded to another host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class ComfyUIClient:
    """HTTP client for ComfyUI's prompt, history and image routes."""

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:8188",
        timeout: float = 15.0,
        *,
        max_json_response_bytes: int = _JSON_RESPONSE_LIMIT,
        max_image_response_bytes: int = _IMAGE_RESPONSE_LIMIT,
    ):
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
        self._validate_positive_integer(max_json_response_bytes, "max_json_response_bytes")
        self._validate_positive_integer(max_image_response_bytes, "max_image_response_bytes")
        self.base_url = base_url.rstrip("/")
        self.timeout = float(timeout)
        self.max_json_response_bytes = max_json_response_bytes
        self.max_image_response_bytes = max_image_response_bytes
        self._active_lock = threading.Lock()
        self._active_prompt_ids: set[str] = set()
        self._pending_submissions = 0

    @staticmethod
    def _validate_positive_finite(value: float, name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must be a finite number greater than zero.")
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"{name} must be a finite number greater than zero.")

    @staticmethod
    def _validate_positive_integer(value: int, name: str) -> None:
        if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
            raise ValueError(f"{name} must be a positive integer.")

    @staticmethod
    def _validate_prompt_id(prompt_id: str) -> str:
        if not isinstance(prompt_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,128}", prompt_id):
            raise ValueError("prompt_id must contain only letters, numbers, underscores, or hyphens.")
        return prompt_id

    @staticmethod
    def _validate_image_payload(content: bytes, content_type: str) -> None:
        signatures = _IMAGE_SIGNATURES.get(content_type)
        if signatures is None:
            raise ComfyUIError(f"ComfyUI returned an unsupported image format: {content_type or 'unknown'}.")
        if not any(content.startswith(signature) for signature in signatures):
            raise ComfyUIError(
                f"ComfyUI returned invalid image data for {content_type}; the file signature does not match."
            )
        if content_type == "image/webp" and content[8:12] != b"WEBP":
            raise ComfyUIError("ComfyUI returned invalid WebP image data.")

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
        try:
            body = None if payload is None else json.dumps(payload).encode("utf-8")
        except (TypeError, ValueError) as exc:
            raise ComfyUIError(f"Workflow request could not be encoded as JSON: {exc}") from exc
        headers = {"Accept": "application/json" if expect_json else "image/*"}
        if body is not None:
            headers["Content-Type"] = "application/json"
        effective_timeout = self.timeout if request_timeout is None else request_timeout
        self._validate_positive_finite(effective_timeout, "request_timeout")
        response_limit = self.max_json_response_bytes if expect_json else self.max_image_response_bytes
        request = Request(url, data=body, headers=headers, method=method)
        logger.debug("ComfyUI request started: %s %s (timeout=%.3fs)", method, path, effective_timeout)
        try:
            opener = build_opener(_NoRedirectHandler())
            with opener.open(request, timeout=effective_timeout) as response:
                response_headers = response.headers
                content_type = response_headers.get_content_type() if response_headers else ""
                declared_length = response_headers.get("Content-Length") if response_headers else None
                if declared_length is not None:
                    try:
                        if int(declared_length) > response_limit:
                            raise ComfyUIError(
                                f"ComfyUI response for {path} exceeds the {response_limit}-byte safety limit."
                            )
                    except ValueError as exc:
                        raise ComfyUIError(f"ComfyUI returned an invalid Content-Length for {path}.") from exc
                content = response.read(response_limit + 1)
                if len(content) > response_limit:
                    raise ComfyUIError(
                        f"ComfyUI response for {path} exceeds the {response_limit}-byte safety limit."
                    )
        except HTTPError as exc:
            if 300 <= exc.code < 400:
                logger.warning("ComfyUI redirect refused for %s", path)
                raise ComfyUIError(
                    "ComfyUI attempted an HTTP redirect; redirects are disabled to keep all data local."
                ) from exc
            detail = exc.read(1001).decode("utf-8", errors="replace")[:1000]
            logger.warning("ComfyUI returned HTTP %s for %s", exc.code, path)
            raise ComfyUIError(f"ComfyUI returned HTTP {exc.code}: {detail}") from exc
        except ComfyUIError:
            raise
        except (URLError, TimeoutError, OSError) as exc:
            logger.warning("ComfyUI request failed for %s: %s", path, exc)
            raise ComfyUIError(
                f"Cannot reach ComfyUI at {self.base_url}. Start the local server and check its address. ({exc})"
            ) from exc

        if expect_json and not (content_type == "application/json" or content_type.endswith("+json")):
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
            if expected_content_type == "image/":
                self._validate_image_payload(content, content_type)
            logger.debug("ComfyUI response received: %s (%d bytes)", path, len(content))
            return content
        try:
            result = json.loads(content.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ComfyUIError(f"ComfyUI returned invalid JSON for {path}.") from exc
        logger.debug("ComfyUI JSON response received: %s (%d bytes)", path, len(content))
        return result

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

    def get_history(self, prompt_id: str, *, request_timeout: float | None = None) -> dict[str, Any]:
        prompt_id = self._validate_prompt_id(prompt_id)
        result = self._request("GET", f"/history/{prompt_id}", request_timeout=request_timeout)
        if not isinstance(result, dict):
            raise ComfyUIError("Unexpected response from ComfyUI history.")
        return result

    def interrupt(self) -> None:
        """Call ComfyUI's global interrupt endpoint (not prompt-specific)."""
        self._request("POST", "/interrupt", expect_json=False)

    def interrupt_active(self) -> str:
        """Interrupt only when this client has exactly one tracked generation."""
        # Keep the lock through the global request so another submission cannot
        # enter the client between the safety check and ComfyUI's interrupt.
        with self._active_lock:
            if self._pending_submissions:
                raise ComfyUIError(
                    "Cannot safely interrupt while a generation is being submitted. "
                    "ComfyUI exposes only a global interrupt endpoint."
                )
            if not self._active_prompt_ids:
                raise ComfyUIError("No active generation is available to interrupt.")
            if len(self._active_prompt_ids) != 1:
                raise ComfyUIError(
                    "Cannot safely interrupt: multiple generations are active on this client. "
                    "ComfyUI exposes only a global interrupt endpoint."
                )
            prompt_id = next(iter(self._active_prompt_ids))
            try:
                self.interrupt()
            finally:
                self._active_prompt_ids.discard(prompt_id)
            return prompt_id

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
            history = self.get_history(prompt_id, request_timeout=min(self.timeout, remaining))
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
                    try:
                        temporary_path.unlink(missing_ok=True)
                    except OSError:
                        logger.exception("Could not remove temporary image file %s", temporary_path)
                raise
            saved.append(target)
            logger.info("Saved ComfyUI image to %s (%d bytes)", target, len(content))
        return saved

    def generate(
        self,
        workflow: Mapping[str, Any],
        *,
        output_dir: str | Path = "output",
        timeout: float = 900.0,
        poll_interval: float = 1.0,
    ) -> tuple[str, list[Path]]:
        with self._active_lock:
            self._pending_submissions += 1
        try:
            prompt_id = self.submit_prompt(workflow)
        except BaseException:
            with self._active_lock:
                self._pending_submissions -= 1
            raise
        with self._active_lock:
            self._pending_submissions -= 1
            self._active_prompt_ids.add(prompt_id)
        interrupted = False
        try:
            entry = self.wait_for_completion(prompt_id, timeout=timeout, poll_interval=poll_interval)
            return prompt_id, self.download_images(entry, prompt_id, output_dir)
        except KeyboardInterrupt:
            interrupted = True
            raise
        finally:
            if not interrupted:
                with self._active_lock:
                    self._active_prompt_ids.discard(prompt_id)
