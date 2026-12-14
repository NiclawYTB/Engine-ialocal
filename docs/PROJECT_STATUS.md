# Project Status

> Last updated: 2026-12-14
> Status: Main contains the local ComfyUI runtime and HTTP redirect protections. The desktop foundation is proposed in PR #10; no desktop generation or GPU inference is validated.

## Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Main HEAD: 78314e12876910e1f7f2a8e37731d409a476d496
- Reference hardware: AMD Radeon RX 6650 XT, 8 GB VRAM
- Contributor instructions: AGENTS.md

## Implemented on main

- Python package metadata and CLI entry point.
- Dependency-free ComfyUI HTTP client for status, API workflow submission, history polling, and image retrieval.
- Loopback-only ComfyUI URL policy.
- HTTP redirects rejected for all runtime requests, including GET and POST workflow submission.
- Windows Python 3.11/3.12 unit-test workflow.
- Setup, architecture, and GPU compatibility documentation.

Redirect hardening was merged through PR #6 at main commit 78314e1. It prevents the local client from following redirects that could forward workflow data to another service.

## Proposed in open pull requests — not mainline

### PR #8 — runtime reliability (feat/runtime-reliability)
- Cancellation request on CLI Ctrl+C (ComfyUI interrupt is global).
- Prompt-ID and timeout validation.
- JSON, history status, output metadata, and image content-type validation.
- Atomic image output writes and cleanup on failure.
- Regression tests for cancellation, malformed responses, and file handling.
- Branch now includes main through merge commit b34df81. Follow-up Windows CI is running after synchronization.

### PR #9 — hardware inventory (feat/hardware-detection)
- Windows GPU inventory and DXGI dedicated VRAM lookup by PCI IDs.
- Backend prerequisite observations kept separate from runtime/inference validation.
- Automated Windows CI passed on Python 3.11 and 3.12.
- No physical RX 6650 XT DXGI or inference validation.

### PR #10 — desktop foundation (feat/desktop-foundation)
- Tauri 2 host and React/TypeScript/Vite/Tailwind dashboard.
- Narrow check_runtime IPC command invokes the existing CLI without a shell.
- Loopback URL validation in frontend and native host.
- Windows desktop workflow includes frontend tests, TypeScript/Vite build, Rust checks, and no-bundle executable build.
- Branch synchronized with main at merge commit 07aa842. CI after synchronization is pending.

### PR #11 — desktop workspace pages
- Stacked on PR #10. Must be updated to the latest PR #10 head before integration.
- UI pages and generation settings are not connected to image execution.

### PR #12 — model discovery
- Read-only local ComfyUI model discovery and path-safety checks.
- Windows Python 3.11/3.12 CI passed.
- No model downloads, imports, deletion, or inference are implemented.

### PR #13 — concurrent generations
- Stacked on PR #8. Must be updated to the latest PR #8 head before integration.
- Concurrency tests use a local HTTP server; ComfyUI controls actual scheduling and VRAM contention.

## Not implemented or not validated

- Live ComfyUI connection and end-to-end generation on a maintainer Windows 11 machine.
- Successful RX 6650 XT inference with any backend.
- Desktop-triggered image generation.
- Persistent VRAM-aware queue, generation history, or model installation.
- Runtime process installation/lifecycle management.
- Windows installer or packaged release.
- Repository license selection.

## Validation facts

- Main runtime baseline has passed Windows Python 3.11/3.12 CI.
- PR #9 and PR #12 have passed their reported Windows Python 3.11/3.12 test runs.
- PR #10's previous Windows CI passed; synchronization commit 07aa842 requires a fresh run.
- No physical GPU test or live ComfyUI generation is claimed.

## Next integration sequence

1. Complete PR #8 Windows CI on its synchronized head, then update stacked PR #13.
2. Complete PR #10 Windows desktop CI on its synchronized head, then update stacked PR #11.
3. Re-review independent PRs #9 and #12, then let the maintainer/QA decide integration order.
4. Validate live ComfyUI and a real target-GPU generation before claiming backend support.
