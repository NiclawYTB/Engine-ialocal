# Project Status

> Last updated: 2026-12-14  
> Status: Initial Python runtime adapter implemented; redirect hardening added on a follow-up branch; live ComfyUI and GPU validation pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The first runtime implementation is under review in feat/comfyui-runtime-poc. The redirect-hardening follow-up is on security/block-comfyui-redirects and targets the same runtime work. Neither branch is merged into main.

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The initial reference GPU is AMD Radeon RX 6650 XT with 8 GB VRAM.

The first user journey is intentionally narrow: start a local ComfyUI server, export a workflow in API format, submit it from LocalAI Engine, wait for completion, and save the generated image locally.

## 3. Implemented in the runtime branches

- [x] Python package metadata and CLI entry point.
- [x] Dependency-free ComfyUI HTTP client using Python standard library.
- [x] Local runtime status check using ComfyUI system information.
- [x] API-format workflow submission to ComfyUI.
- [x] Polling of workflow history until success or failure.
- [x] Retrieval of generated images through ComfyUI's view endpoint.
- [x] Loopback-only URL policy.
- [x] HTTP redirects refused for all runtime requests, preventing a local endpoint from forwarding prompts or workflow payloads to another host.
- [x] Regression test uses two local HTTP servers to verify that a redirect target is never contacted.
- [x] Unit tests covering URL restrictions, submission, workflow errors, completion polling, and image saving.
- [x] Windows GitHub Actions workflow for Python 3.11 and 3.12.
- [x] Setup guide, architecture overview, runtime decision record, and GPU compatibility matrix.

These are implemented code paths. The new redirect regression test still requires CI execution on this follow-up PR.

## 4. Not implemented yet

- [ ] Successful live ComfyUI connection verified on a maintainer machine.
- [ ] Successful end-to-end image generation verified on RX 6650 XT.
- [ ] GPU/backend detection owned by LocalAI Engine.
- [ ] Desktop application / user interface.
- [ ] Runtime process installation and lifecycle management.
- [ ] Model manager and model storage UX.
- [ ] Persistent generation queue, history, and settings.
- [ ] Benchmarking and performance monitoring.
- [ ] Windows installer / packaged release.
- [ ] Repository license selection.

## 5. Architecture decisions

- Python core with a small ComfyUI adapter for the first runtime proof of concept.
- Python standard library only for the initial client; no extra HTTP dependency.
- ComfyUI API-format workflow JSON is the initial generation contract.
- The adapter only accepts loopback server URLs and refuses all HTTP redirects.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md and docs/adr/0001-comfyui-runtime.md.

## 6. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported. See docs/GPU_COMPATIBILITY.md for the required evidence.

## 7. Validation performed

- Repository instructions, status, roadmap, README, source tree, branches, commits, pull requests, and issues were inspected before implementation.
- GitHub Actions run 49295222776 was reported as successful on Windows for Python 3.11 and Python 3.12 on the initial runtime PR.
- A redirect regression test was added on the follow-up branch; its CI result is pending.
- No live ComfyUI server was available for integration testing.
- No RX 6650 XT generation or performance test has been performed.

## 8. Next recommended task

Run the new redirect regression test and full unit suite on Windows CI, then validate a live ComfyUI connection and one end-to-end generation on a documented test machine. Record the exact GPU, driver, runtime, model, settings, and result before changing the compatibility matrix.
