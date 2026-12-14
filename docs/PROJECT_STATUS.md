# Project Status

> Last updated: 2026-12-14  
> Status: Initial ComfyUI runtime prototype is proposed in PR #2. Redirect hardening is proposed in PR #4. Live ComfyUI and RX 6650 XT validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Initial runtime implementation: PR #2, branch feat/comfyui-runtime-poc (open; not merged).
- Redirect hardening: PR #4, branch fix/comfyui-no-redirects (open; not merged).
- History response validation: proposed in this follow-up branch; not merged.

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The initial reference GPU is AMD Radeon RX 6650 XT with 8 GB VRAM.

The first user journey is intentionally narrow: connect to a local ComfyUI server, submit an API-format workflow, wait for completion, and save generated images locally.

## 3. Implemented in the runtime prototype (PR #2)

- Python package metadata and CLI entry point.
- Dependency-free ComfyUI HTTP client.
- Local runtime status check, API workflow submission, history polling, and image retrieval.
- Loopback-only base URL validation.
- Unit tests and Windows CI for Python 3.11 and 3.12.
- Setup, architecture, and GPU compatibility documentation.

## 4. Proposed reliability improvement

- Validate the shape of ComfyUI's history `status` field before accessing it.
- Return a clear `ComfyUIError` for malformed status payloads instead of leaking an `AttributeError` traceback through the CLI.
- Add regression coverage for string, list, and numeric status values.

## 5. Not implemented or not validated

- Live ComfyUI connection and end-to-end generation on Windows 11.
- Successful generation on RX 6650 XT; no backend is validated.
- GPU/backend detection and VRAM reporting.
- Desktop application, model manager, queue persistence, history UI, and settings UI.
- Monitoring, benchmarks, Windows packaging, and installer.
- Repository license selection.

## 6. GPU compatibility

No GPU/backend combination is validated. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported until tested on the exact hardware and software stack. See docs/GPU_COMPATIBILITY.md.

## 7. Validation performed

- Read AGENTS.md, PROJECT_STATUS.md, ROADMAP.md, README.md, inspected branches, recent commits, PR #2, and the concurrent redirect-hardening PR #4 before making this independent change.
- The existing PR #2 reports Windows CI run 49295222776 passing for Python 3.11 and 3.12.
- This follow-up adds regression tests for malformed history status values; CI result is pending.
- No live ComfyUI server or RX 6650 XT generation test was available in this session.

## 8. Next recommended task

Run the Windows CI and validate the runtime against a live local ComfyUI server. Then perform and document one complete image generation on the RX 6650 XT before starting the desktop shell.
