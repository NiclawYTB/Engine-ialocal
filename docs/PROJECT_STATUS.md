# Project Status

> Last updated: 2026-12-14
> Status: ComfyUI runtime MVP is on main; reliability and hardware-inventory improvements are proposed in separate pull requests; live ComfyUI and physical GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The initial runtime implementation was merged through PR #2. Redirect hardening is proposed separately in PR #6. The reliability follow-up is proposed in PR #8. Hardware inventory and backend discovery are proposed in PR #9. PR #7's history-status validation change was merged into feat/comfyui-runtime-poc, not main, and remains to be brought into the mainline separately.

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
- [x] Unit tests for URL restrictions, submission, workflow errors, completion polling, and image saving.
- [x] Windows GitHub Actions workflow for Python 3.11 and 3.12.

## 4. Proposed reliability improvements (PR #6 and PR #8)

- [ ] Refuse all HTTP redirects for runtime requests (PR #6).
- [ ] Add a two-local-server regression test proving redirect destinations are never contacted (PR #6).
- [ ] Add explicit ComfyUI interruption on CLI Ctrl+C (PR #8).
- [ ] Validate prompt IDs before using them in history routes (PR #8).
- [ ] Reject zero, negative, NaN, and infinite request/poll/wait timeouts (PR #8).
- [ ] Save downloaded images through same-directory temporary files and atomic replacement (PR #8).

These changes remain proposed until their respective pull requests are merged.

## 5. Proposed hardware inventory (PR #9)

- [x] Read-only Windows inventory for display adapters, PCI vendor/device IDs, driver versions, CPU/core counts, OS version/build, and total/available system RAM.
- [x] Standalone JSON command: localai-engine-hardware.
- [x] Explicit null values and diagnostics when information is unavailable.
- [x] DXGI dedicated VRAM capacity query matched by exact PCI vendor/device ID; legacy AdapterRAM is ignored.
- [x] Non-invasive candidate detection for DirectML, Vulkan, ROCm/HIP, and CPU; no backend is marked inference-validated.
- [x] Automated simulations for DXGI memory matching, missing VRAM, unavailable PowerShell, backend prerequisites, and JSON output.

Not validated by PR #9:
- [ ] DXGI query on a real Windows 11 host and physical RX 6650 XT.
- [ ] Actual GPU memory usage monitoring.
- [ ] Actual backend initialization, model load, or image generation.
- [ ] Hardware behavior with multiple physical/display adapters on maintainer hardware.

## 6. Not implemented or not validated yet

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

## 7. Architecture decisions

- Python core with a small ComfyUI adapter for the first runtime proof of concept.
- Python standard library only for the initial client; no extra HTTP dependency.
- ComfyUI API-format workflow JSON is the initial generation contract.
- The adapter only accepts loopback server URLs.
- Hardware inventory is independent of backend initialization and does not claim inference support.
- Backend candidate discovery checks packages/loaders only; the running ComfyUI environment remains authoritative for actual runtime selection.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md, docs/GPU_COMPATIBILITY.md, and docs/adr/0001-comfyui-runtime.md.

## 8. GPU compatibility

No GPU/backend combination is validated yet. DirectML is a candidate for a controlled experiment, not a supported backend. Vulkan remains unverified. ROCm/HIP Windows support is version- and component-specific; the RX 6650 XT is absent from AMD's current ROCm 7.2.1 PyTorch-on-Windows GPU list. CPU inference is also not benchmarked here. See docs/GPU_COMPATIBILITY.md.

## 9. Validation performed

- Existing Windows CI runs passed for Python 3.11 and 3.12 on the runtime baseline.
- PR #6 and PR #8 each have separate Windows CI validation; check their pull requests for current results.
- PR #9's earlier hardware suite passed on Windows for Python 3.11 and 3.12; the expanded DXGI/backend-detection tests are awaiting the current CI run.
- Windows CIM and DXGI adapter responses are simulated in automated tests; no physical Windows 11 host test has been performed.
- No live ComfyUI server or RX 6650 XT inference test has been performed.

## 10. Next recommended task

Run localai-engine-hardware on Windows 11 and verify exact PCI matching, DXGI capacity, AMD driver version, CPU/RAM values, and the actual ComfyUI Python environment. Then validate a live ComfyUI connection and one end-to-end generation on the documented RX 6650 XT machine.
