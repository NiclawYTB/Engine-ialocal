# Project Status

> Last updated: 2026-12-14  
> Status: ComfyUI runtime MVP and HTTP redirect hardening are on main; runtime reliability and concurrent-generation follow-ups remain open in PRs #8 and #13; live ComfyUI and GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The initial runtime implementation was merged through PR #2 and HTTP redirect hardening through PR #6 (main HEAD 78314e1). Runtime reliability is proposed in PR #8; this concurrency follow-up is stacked on PR #8 and does not duplicate its cancellation, response-validation, or atomic-download changes. PR #8 must be rebased onto the updated main before it is merged.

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
- [x] Refuse HTTP redirects for all runtime requests, including POST workflow redirects (merged through PR #6).
- [x] Unit tests for URL restrictions, submission, workflow errors, completion polling, and image saving.
- [x] Windows GitHub Actions workflow for Python 3.11 and 3.12.

## 4. Proposed reliability improvements (feat/runtime-reliability)

- [x] Add an explicit ComfyUI interrupt request and send it on CLI Ctrl+C during generation.
- [x] Validate prompt IDs before using them in history routes.
- [x] Reject zero, negative, NaN, and infinite request/poll/wait timeouts.
- [x] Save downloaded images through same-directory temporary files and atomic replacement.
- [x] Add regression tests for cancellation requests, unsafe IDs, invalid timing values, Windows-style filenames, and failed atomic replacement cleanup.
- [x] Validate JSON response content types and reject malformed history status/output metadata.
- [x] Validate image response content types before writing files; fsync temporary files and clean up after any failed write/replace.

These changes are committed on the reliability branch. Windows GitHub Actions run 49300174483 passed the full unit-test suite on Python 3.11 and 3.12. The interrupt endpoint is global in ComfyUI and is not scoped to a single prompt. HTTP response shape checks are based on the ComfyUI API contract; live-version compatibility remains unverified.

## 5. Additional runtime concurrency and transport validation (feat/comfyui-concurrent-generations)

- [x] Exercise two simultaneous `generate()` calls against one local HTTP test server and verify prompt/image isolation.
- [x] Cap each history request's socket timeout by the remaining generation wait budget (urllib's timeout is not a strict wall-clock deadline for slow-drip responses).
- [x] Add regression coverage for connection failures, HTTP 503 responses, and no automatic workflow-submission retry.
- [x] Document that ComfyUI schedules concurrent prompts and that LocalAI Engine does not yet impose a queue or VRAM-aware concurrency limit.
- [x] Document that ComfyUI's global interrupt endpoint is unsafe for per-generation cancellation when multiple prompts are active.

This follow-up is based on `feat/runtime-reliability` and is intentionally proposed as a child PR until that prerequisite is merged. Automated concurrency tests use a local HTTP test server, not a live ComfyUI instance. Windows GitHub Actions run 49319212086 passed all 22 unit tests on both Python 3.11 and 3.12.

## 6. Not implemented or not validated yet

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

## 7. Architecture decisions

- Python core with a small ComfyUI adapter for the first runtime proof of concept.
- Python standard library only for the initial client; no extra HTTP dependency.
- ComfyUI API-format workflow JSON is the initial generation contract.
- The adapter only accepts loopback server URLs.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md and docs/adr/0001-comfyui-runtime.md.

## 8. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported until tested. See docs/GPU_COMPATIBILITY.md for the required evidence.

## 9. Validation performed

- Mandatory repository instructions, status, roadmap, README, source, tests, branches, commits, pull requests #2/#6/#7, and recent GitHub Actions runs were inspected before implementation.
- Existing Windows CI runs passed for Python 3.11 and 3.12 on the runtime baseline.
- Windows GitHub Actions run 49300174483 passed on Python 3.11 and 3.12 for the expanded reliability suite.
- PR #6's POST redirect regressions (307/308) passed on Windows in run 49299856266 on Python 3.11 and 3.12.
- No live ComfyUI server was available for integration testing.
- No RX 6650 XT generation or performance test has been performed.

## 10. Next recommended task

Rebase PR #8 onto current main (PR #6 is already merged), then integrate this stacked concurrency follow-up. Afterward run a live ComfyUI smoke test with two independent workflows and record scheduling, cancellation, and VRAM behavior on a documented Windows 11 machine. Record the exact GPU, driver, runtime, model, settings, and output before changing the compatibility matrix.
