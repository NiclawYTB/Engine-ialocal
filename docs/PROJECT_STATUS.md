# Project Status

> Last updated: 2026-12-14  
> Status: Initial Python runtime adapter implemented; automated tests pass; live ComfyUI and GPU validation pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md
- Current runtime implementation is proposed in PR #2 on feat/comfyui-runtime-poc; it has not been merged into main.

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The initial reference GPU is AMD Radeon RX 6650 XT with 8 GB VRAM.

The first user journey is intentionally narrow: start a local ComfyUI server, export a workflow in API format, submit it from LocalAI Engine, wait for completion, and save the generated image locally.

## 3. Implemented in the runtime PR branch

- [x] Python package metadata and CLI entry point.
- [x] Dependency-free ComfyUI HTTP client using Python standard library.
- [x] Local runtime status check using ComfyUI system information.
- [x] API-format workflow submission to ComfyUI.
- [x] Polling of workflow history until success or failure.
- [x] Retrieval of generated images through ComfyUI's view endpoint.
- [x] Loopback-only URL validation and redirect blocking to prevent a local runtime from forwarding requests to a remote host.
- [x] Unit tests covering URL restrictions, redirect rejection, submission, workflow errors, completion polling, and image saving.
- [x] Windows GitHub Actions workflow for Python 3.11 and 3.12.
- [x] Setup guide, architecture overview, runtime decision record, and GPU compatibility matrix.

These are implemented code paths and documentation, not proof of a successful generation on the target GPU.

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
- The adapter only accepts loopback server URLs and refuses HTTP redirects.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md and docs/adr/0001-comfyui-runtime.md.

## 6. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported. See docs/GPU_COMPATIBILITY.md for the required evidence.

## 7. Validation performed

- Repository instructions, status, roadmap, README, source tree, branches, commits, pull requests, and issues were inspected before this session's changes.
- The existing PR #2 reports a successful Windows GitHub Actions run (49295222776) for Python 3.11 and 3.12.
- This follow-up adds a regression test for redirect rejection. Its CI result is pending; no local Windows run or live ComfyUI test was performed during this session.
- No RX 6650 XT generation or performance test has been performed.

## 8. Next recommended task

Run the runtime on Windows 11 with a live local ComfyUI instance, then record the exact GPU, driver, ComfyUI version, backend, model, image settings, and output. After the live runtime proof, implement a small hardware capability report without labeling untested backends as supported.
