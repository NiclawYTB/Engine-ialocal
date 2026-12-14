# Project Status

> Last updated: 2026-12-14
> Status: ComfyUI runtime MVP is on main; reliability and hardware-inventory follow-ups are proposed in separate pull requests; live ComfyUI and GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The initial runtime implementation was merged through PR #2. Redirect hardening is proposed separately in PR #6. The reliability follow-up is proposed in PR #8. Hardware inventory is proposed in PR #9. PR #7's history-status validation change was merged into feat/comfyui-runtime-poc, not main, and remains to be brought into the mainline separately.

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

- [x] Read-only Windows inventory for display adapters, PCI vendor IDs, driver versions, CPU, core counts, OS version/build, and total/available system RAM.
- [x] Standalone JSON command: localai-engine-hardware.
- [x] Explicit null values and diagnostics when information is unavailable.
- [x] Refuse to expose legacy Windows AdapterRAM as a trustworthy VRAM capacity.
- [x] Automated tests for vendor mapping, mocked Windows data, missing PowerShell, non-Windows behavior, JSON serialization, and CLI output.

Not validated by PR #9:
- [ ] Execution on a real Windows 11 host.
- [ ] Detection against a physical RX 6650 XT.
- [ ] Reliable dedicated VRAM capacity/usage measurement.
- [ ] Any inference backend initialization, model load, or image generation.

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
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md, docs/GPU_COMPATIBILITY.md, and docs/adr/0001-comfyui-runtime.md.

## 8. GPU compatibility

No GPU/backend combination is validated yet. DirectML is a candidate for a controlled experiment, not a supported backend. Vulkan remains unverified. ROCm/HIP Windows support is version- and component-specific; the RX 6650 XT is absent from AMD's current ROCm 7.2.1 PyTorch-on-Windows GPU list. CPU inference is also not benchmarked here. See docs/GPU_COMPATIBILITY.md.

## 9. Validation performed

- Existing Windows CI runs passed for Python 3.11 and 3.12 on the runtime baseline.
- PR #6 and PR #8 each have separate Windows CI validation; check their pull requests for current results.
- PR #9 hardware tests passed on Windows CI for Python 3.11 and 3.12 (see PR #9 Actions).
- Hardware behavior tests mock Windows CIM responses; no physical Windows 11 host test has been performed.
- No live ComfyUI server or RX 6650 XT inference test has been performed.

## 10. Next recommended task

Run the standalone hardware command on Windows 11 and verify GPU identity, driver data, RAM values, and a reliable VRAM source. Then validate a live ComfyUI connection and one end-to-end generation on the documented RX 6650 XT machine.
