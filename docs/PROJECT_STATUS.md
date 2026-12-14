# Project Status

> Last updated: 2026-12-14
> Status: ComfyUI runtime MVP is on main; reliability and hardware-inventory improvements are proposed in separate pull requests; live ComfyUI and physical GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Main HEAD synchronized into this PR branch: 78314e12876910e1f7f2a8e37731d409a476d496 (PR #6 redirect hardening preserved)
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The initial runtime implementation was merged through PR #2. Redirect hardening from PR #6 is merged into main at 78314e1. Runtime reliability is proposed in PR #8; Windows CI is being rerun after synchronization. Hardware inventory and backend discovery are proposed in PR #9. Desktop foundation/workspace are proposed in PRs #10 and #11, model discovery in PR #12, and concurrent-generation coverage in stacked PR #13. PR #7's history-status validation change was merged into feat/comfyui-runtime-poc, not main, and remains to be brought into the mainline separately.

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

## 4. Pending reliability improvements (feat/runtime-reliability, PR #8)

- [ ] Add an explicit ComfyUI interrupt request and send it on CLI Ctrl+C during generation.
- [ ] Validate prompt IDs before using them in history routes.
- [ ] Reject zero, negative, NaN, and infinite request/poll/wait timeouts.
- [ ] Save downloaded images through same-directory temporary files and atomic replacement.
- [ ] Add regression tests for cancellation requests, unsafe IDs, invalid timing values, Windows-style filenames, and failed atomic replacement cleanup.
- [ ] Validate JSON response content types and reject malformed history status/output metadata.
- [ ] Validate image response content types before writing files; fsync temporary files and clean up after any failed write/replace.

These changes are present only on the open PR #8 branch and are not implemented on main. Earlier run 49300174483 passed before synchronization. The subsequent run 49326453001 failed because two redirect tests passed the Thread target as a positional argument; the branch was corrected in commit cd498e6 and synchronized with main through merge commit b34df81. Windows CI run 49353851140 then passed on Python 3.11 and 3.12. The interrupt endpoint is global in ComfyUI and is not scoped to a single prompt. HTTP response shape checks are based on the ComfyUI API contract; live-version compatibility remains unverified.

## 5. Proposed hardware inventory and backend discovery (feat/hardware-detection, PR #9)

- [x] Read-only Windows inventory for display adapters, PCI vendor/device IDs, driver versions, CPU/core counts, OS version/build, and total/available system RAM.
- [x] Standalone JSON command: localai-engine-hardware.
- [x] Explicit null values and diagnostics when information is unavailable.
- [x] DXGI dedicated VRAM capacity query matched by exact PCI vendor/device ID; legacy AdapterRAM is ignored.
- [x] Reject ambiguous duplicate PCI matches when DXGI reports conflicting dedicated-memory capacities.
- [x] Separate prerequisite detection, backend availability status, experimental state, runtime initialization, and inference validation in the JSON schema.
- [x] Non-invasive candidate detection for DirectML, Vulkan, ROCm/HIP, and CPU; no backend is marked inference-validated.
- [x] Automated simulations for DXGI memory matching, missing VRAM, unavailable PowerShell, backend prerequisites, no-GPU results, and JSON output.

Not validated by PR #9:
- [ ] DXGI query on a real Windows 11 host and physical RX 6650 XT.
- [ ] Actual GPU memory usage monitoring.
- [ ] Actual backend initialization, model load, or image generation.
- [ ] Hardware behavior with multiple physical/display adapters on maintainer hardware.
- [ ] Confirm the DXGI COM interface path on a real Windows 11 host; current tests use mocked adapter records.

## 6. Not implemented or not validated yet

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

- Mandatory repository instructions, status, roadmap, README, source, tests, branches, commits, pull requests, and recent GitHub Actions runs were inspected before implementation.
- Existing Windows CI runs passed for Python 3.11 and 3.12 on the runtime baseline.
- Windows GitHub Actions run 49300174483 passed on Python 3.11 and 3.12 for the expanded reliability suite on PR #8.
- PR #6's POST redirect regressions (307/308) passed on Windows in run 49299856266 on Python 3.11 and 3.12.
- PR #9 validation run 49327409032 passed on Windows for Python 3.11 and 3.12; each job installed the editable package and passed all 27 unit tests.
- Earlier branch push run 49327190126 also passed on Windows for Python 3.11 and 3.12 (27 tests per job).
- Earlier failed runs exposed a Python test-file line-continuation syntax error introduced during test expansion; it was corrected before the successful runs.
- Windows CIM and DXGI adapter responses are simulated in automated tests; no physical Windows 11 host test has been performed.
- The feature branch now contains a merge commit with current main and preserves the mainline ComfyUI redirect hardening from PR #6.
- No live ComfyUI server or RX 6650 XT inference test has been performed.

## 10. Next recommended task

Run localai-engine-hardware on Windows 11 and verify exact PCI matching, DXGI capacity, AMD driver version, CPU/RAM values, and the actual ComfyUI Python environment. Then validate a live ComfyUI connection and one end-to-end generation on the documented RX 6650 XT machine.
