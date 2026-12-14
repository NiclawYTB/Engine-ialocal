# Project Status

> Last updated: 2026-12-14  
> Status: ComfyUI runtime MVP and redirect blocking are on main; PR #8 carries runtime reliability safeguards; live ComfyUI and GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The initial runtime implementation was merged through PR #2. Redirect hardening from PR #6 is now merged into main at 78314e1. PR #8 contains the redirect-blocking implementation and GET/POST regression tests alongside its timeout, prompt-ID, MIME, HTTP-error, cancellation, and atomic-save safeguards. The branch now includes current main (78314e1) through merge commit b34df81; the PR remains open and unmerged. The synchronized Windows CI run 49353851140 passed on Python 3.11 and 3.12. PR #13 is stacked on PR #8 for concurrent-generation isolation and bounded history waits.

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

## 4. Reliability improvements on feat/runtime-reliability (PR #8)

- [x] Add an explicit ComfyUI interrupt request and send it on CLI Ctrl+C during generation.
- [x] Validate prompt IDs before using them in history routes.
- [x] Reject zero, negative, NaN, and infinite request/poll/wait timeouts.
- [x] Save downloaded images through same-directory temporary files and atomic replacement.
- [x] Add regression tests for cancellation requests, unsafe IDs, invalid timing values, Windows-style filenames, and failed atomic replacement cleanup.
- [x] Validate JSON response content types and reject malformed history status/output metadata.
- [x] Validate image response content types before writing files; fsync temporary files and clean up after any failed write/replace.

Redirect blocking is inherited from PR #6 and regression-tested for GET plus POST 307/308. Windows GitHub Actions run 49300174483 passed the pre-synchronization reliability suite on Python 3.11 and 3.12. The two redirect regression tests initially failed in run 49326453001 on both versions because their Thread constructors passed the target callable positionally; commit cd498e6 corrected all three constructors. After synchronizing with main, Windows CI run 49353851140 passed on Python 3.11 and 3.12. PR #13 adds concurrent-generation and bounded-wait coverage on top of PR #8. The interrupt endpoint is global in ComfyUI and is not scoped to a single prompt. Live-version compatibility remains unverified.

## 5. Not implemented or not validated yet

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

## 6. Architecture decisions

- Python core with a small ComfyUI adapter for the first runtime proof of concept.
- Python standard library only for the initial client; no extra HTTP dependency.
- ComfyUI API-format workflow JSON is the initial generation contract.
- The adapter only accepts loopback server URLs.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md and docs/adr/0001-comfyui-runtime.md.

## 7. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported until tested. See docs/GPU_COMPATIBILITY.md for the required evidence.

## 8. Validation performed

- Mandatory repository instructions, status, roadmap, README, source, tests, branches, commits, pull requests #2/#6/#7, and recent GitHub Actions runs were inspected before implementation.
- Existing Windows CI runs passed for Python 3.11 and 3.12 on the runtime baseline.
- Windows GitHub Actions run 49300174483 passed on Python 3.11 and 3.12 for the pre-synchronization reliability suite.
- Windows GitHub Actions run 49353851140 passed on Python 3.11 and 3.12 after merge commit b34df81 synchronized the branch with current main.
- PR #6's POST redirect regressions (307/308) passed on Windows in run 49299856266 on Python 3.11 and 3.12.
- No live ComfyUI server was available for integration testing.
- No RX 6650 XT generation or performance test has been performed.

## 9. Next recommended task

PR #8 is synchronized with current main and its Windows Python 3.11/3.12 suite passes. Next update dependent PR #13 to include the latest PR #8 head and rerun its tests. Finally run a live ComfyUI smoke test and one end-to-end image generation on a documented Windows 11 machine. Record the exact GPU, driver, runtime, model, settings, and output before changing the compatibility matrix.
