# Project Status

> Last updated: 2026-12-14
> Status: Main contains the local ComfyUI runtime and HTTP redirect protections. Desktop foundation and workspace UI remain proposed in stacked PRs #10 and #11.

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

Redirect hardening was merged through PR #6 at main commit 78314e1. No GPU/backend is validated by this code.

## Proposed in open pull requests — not mainline

### PR #8 — runtime reliability
- Cancellation request on CLI Ctrl+C (ComfyUI interrupt is global).
- Prompt-ID and timeout validation, strict response validation, image content-type checks, and atomic image writes.
- Branch synchronized with main. The Thread test-server constructor issue was fixed; Windows Python 3.11/3.12 CI passed on the code-fix commit. CI on the latest synchronized/documented head is being rechecked.

### PR #9 — hardware inventory
- Windows GPU inventory and DXGI dedicated VRAM lookup by PCI IDs.
- Backend prerequisites separated from runtime initialization and inference validation.
- Windows Python 3.11/3.12 CI passed. No physical RX 6650 XT DXGI or inference validation.

### PR #10 — desktop foundation (base PR for #11)
- Tauri 2 host and React/TypeScript/Vite/Tailwind dashboard.
- Narrow check_runtime IPC command invokes the existing CLI without a shell.
- Loopback URL validation in frontend and native host.
- Branch synchronized with main. Windows desktop workflow rerun is in progress; previous workflow passed Python tests but did not yet validate the new synchronized desktop head.

### PR #11 — desktop workspace pages (this branch)
- Branch now includes the latest PR #10 head 832cbe0 as an ancestor.
- Adds overview, generation, models, gallery, history, and settings navigation.
- Generation settings form validates prompt, dimensions, steps, CFG, and seed; settings are stored locally.
- Models, gallery, and history remain honest empty states. Image execution is disabled because no reviewed workflow mapping exists.
- Previous Windows frontend/type-check/build checks passed on an earlier head; CI after dependency synchronization is pending.

### PR #12 — model discovery
- Read-only local ComfyUI model discovery and path-safety checks.
- Windows Python 3.11/3.12 CI passed. No model downloads, imports, deletion, or inference are implemented.

### PR #13 — concurrent generations
- Stacked on PR #8 and still requires the latest PR #8 head before it can be considered synchronized.
- Tests use a local HTTP server; ComfyUI controls actual scheduling and VRAM contention.

## Not implemented or not validated

- Live ComfyUI connection and end-to-end generation on a maintainer Windows 11 machine.
- Successful RX 6650 XT inference with any backend.
- Desktop-triggered image generation.
- Persistent VRAM-aware queue, generation history, or model installation.
- Runtime process installation/lifecycle management.
- Windows installer or packaged release.
- Repository license selection.

## Integration sequence

1. Complete PR #8 Windows CI, then update stacked PR #13.
2. Complete PR #10 Windows desktop CI, then validate PR #11 on its synchronized base.
3. Re-review independent PRs #9 and #12; QA/maintainer controls merge order.
4. Validate live ComfyUI and a real target-GPU generation before claiming backend support.
