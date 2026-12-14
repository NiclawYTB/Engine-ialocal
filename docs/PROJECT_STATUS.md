# Project Status

> Last updated: 2026-12-14
> Status: ComfyUI runtime is merged into main; redirect hardening is proposed in PR #6; hardware inventory is implemented on feat/hardware-detection but Windows-host and GPU validation remain pending.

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

## 4. Hardware inventory branch

Implemented on feat/hardware-detection (pending review and merge):
- [x] Read-only Windows inventory for display adapters, vendor IDs, driver versions, CPU, core counts, OS version/build, and total/available system RAM.
- [x] JSON CLI command: localai-engine hardware.
- [x] Explicit null values and diagnostics when information is unavailable.
- [x] Do not expose the legacy Windows AdapterRAM value as a trustworthy VRAM capacity.
- [x] Automated unit tests for vendor mapping, mocked Windows data, missing PowerShell, non-Windows behavior, and JSON serialization.

Not validated by this branch:
- [ ] Execution on a real Windows 11 host.
- [ ] Detection against a physical RX 6650 XT.
- [ ] Reliable dedicated VRAM capacity/usage measurement.
- [ ] Any inference backend initialization, model load, or image generation.

## 5. Not implemented or not validated yet

- [ ] History status payload validation from PR #7 is not yet on main.
- [ ] Successful live ComfyUI connection verified on a maintainer machine.
- [ ] Successful end-to-end image generation verified on RX 6650 XT.
- [ ] Backend initialization and inference validation for DirectML, Vulkan, ROCm/HIP, and CPU.
- [ ] Desktop application / user interface.
- [ ] Runtime process installation and lifecycle management.
- [ ] Model manager and model storage UX.
- [ ] Persistent generation queue, history, and settings.
- [ ] Benchmarking and performance monitoring.
- [ ] Windows installer / packaged release.
- [ ] Repository license selection.

## 6. Architecture decisions

- Python core with a small ComfyUI adapter for the first runtime proof of concept.
- Python standard library only for the initial client; no extra HTTP dependency.
- ComfyUI API-format workflow JSON is the initial generation contract.
- The adapter only accepts loopback server URLs.
- Hardware inventory is independent of backend initialization and does not claim inference support.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md, docs/GPU_COMPATIBILITY.md, and docs/adr/0001-comfyui-runtime.md.

## 7. GPU compatibility

No GPU/backend combination is validated yet. DirectML is a candidate for a controlled experiment, not a supported backend. Vulkan remains unverified. ROCm/HIP Windows support is version- and component-specific; the RX 6650 XT is absent from AMD's current ROCm 7.2.1 PyTorch-on-Windows GPU list. CPU inference is also not benchmarked here. See docs/GPU_COMPATIBILITY.md.

## 8. Validation performed

- GitHub Actions run 49296899700 passed on Windows for the main runtime baseline.
- GitHub Actions run 49297075906 passed on Windows for Python 3.11 and 3.12 on feat/comfyui-runtime-poc, which includes the separate PR #7 history-status validation change.
- PR #6's redirect regression test has not yet been run in CI; PR #6 now targets main; its Windows pull_request validation is pending.
- Hardware detection: 5 unit tests passed locally in a non-Windows environment, with Windows CIM output mocked. This is not a Windows-host test.
- No live ComfyUI server was available for integration testing.
- No RX 6650 XT generation or performance test has been performed.

## 9. Next recommended tasks

1. Run PR #6's redirect regression test and full suite in Windows CI, then merge only with maintainer approval.
2. Bring PR #7's history-status validation fix onto main in a separate focused PR.
3. Run the new hardware command on Windows 11 and verify device IDs, driver data, RAM values, and a reliable VRAM source.
4. Validate a live ComfyUI connection and one end-to-end generation on the documented RX 6650 XT machine.
