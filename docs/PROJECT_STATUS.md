# Project Status

> Last updated: 2026-12-14  
> Status: The initial ComfyUI Python runtime is merged into main. Redirect hardening is proposed in PR #6; live ComfyUI and GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Main HEAD at this update: ffd26e3b1463bece799d9e4d0a91556920dfb0d6
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The first runtime implementation was merged into main by PR #2. Redirect hardening is proposed in PR #6 from security/block-comfyui-redirects, now targeting main. PR #7's history-status validation change was merged into feat/comfyui-runtime-poc, not main, and remains to be brought into the mainline separately.

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The initial reference GPU is AMD Radeon RX 6650 XT with 8 GB VRAM.

The first user journey is intentionally narrow: start a local ComfyUI server, export a workflow in API format, submit it from LocalAI Engine, wait for completion, and save the generated image locally.

## 3. Implemented on main

- [x] Python package metadata and CLI entry point.
- [x] Dependency-free ComfyUI HTTP client using Python standard library.
- [x] Local runtime status check using ComfyUI system information.
- [x] API-format workflow submission to ComfyUI.
- [x] Polling of workflow history until success or failure.
- [x] Retrieval of generated images through ComfyUI's view endpoint.
- [x] Loopback-only URL policy.
- [x] Unit tests covering URL restrictions, submission, workflow errors, completion polling, and image saving.
- [x] Windows GitHub Actions workflow for Python 3.11 and 3.12.
- [x] Setup guide, architecture overview, runtime decision record, and GPU compatibility matrix.

Proposed in PR #6 (not yet merged):
- [ ] Refuse all HTTP redirects for runtime requests.
- [ ] Add a two-local-server regression test proving redirect destinations are never contacted.
- [ ] Document the redirect refusal behavior.

These code paths are not proof of a successful generation on the target GPU.

## 4. Not implemented or not validated yet

- [ ] History status payload validation from PR #7 is not yet on main.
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
- The adapter only accepts loopback server URLs.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md and docs/adr/0001-comfyui-runtime.md.

## 6. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported. See docs/GPU_COMPATIBILITY.md for the required evidence.

## 7. Validation performed

- GitHub Actions run 49296899700 passed on Windows for the main runtime baseline.
- GitHub Actions run 49297075906 passed on Windows for Python 3.11 and 3.12 on feat/comfyui-runtime-poc, which includes the separate PR #7 history-status validation change.
- PR #6's redirect regression test has not yet been run in CI; PR #6 is being retargeted to main so the pull_request workflow can validate it.
- No live ComfyUI server was available for integration testing.
- No RX 6650 XT generation or performance test has been performed.

## 8. Next recommended tasks

1. Run PR #6's redirect regression test and full suite in Windows CI, then merge only with maintainer approval.
2. Bring PR #7's history-status validation fix onto main in a separate focused PR.
3. Validate a live ComfyUI connection and one end-to-end generation on a documented Windows 11 machine. Record the exact GPU, driver, runtime, model, settings, and result before changing the compatibility matrix.
