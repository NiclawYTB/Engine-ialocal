# Project Status

> Last updated: 2026-12-14
> Status: Main contains the local ComfyUI runtime and redirect protections. PR #10's initial Windows executable workflow passed; its expanded Rust-test gate exposed and then received a loopback IPv6 fix. The updated desktop CI is running.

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
- HTTP redirects rejected for all runtime requests, including GET and POST workflow submission (PR #6).
- Windows Python 3.11/3.12 unit-test workflow.
- Setup, architecture, and GPU compatibility documentation.

## Open PRs — proposed, not mainline

### PR #8 — runtime reliability
- Cancellation request on CLI Ctrl+C; ComfyUI interrupt is global.
- Prompt-ID and timeout validation, strict response validation, image content-type checks, and atomic image writes.
- Synchronized with main; Windows Python 3.11/3.12 CI passed 21 tests per version in run 49354130981.

### PR #9 — hardware inventory
- Windows GPU inventory, DXGI dedicated VRAM lookup by PCI IDs, and conservative backend status.
- Latest Windows Python 3.11/3.12 CI passed 27 tests per version in run 49354930906.
- No physical RX 6650 XT DXGI or inference validation.

### PR #10 — desktop foundation (this branch)
- Tauri 2 host and React/TypeScript/Vite/Tailwind dashboard.
- Narrow check_runtime IPC command invokes the existing CLI without a shell.
- Loopback URL validation in frontend and native host.
- Branch synchronized with main at merge commit 07aa842.
- Windows desktop workflow run 49354186043 passed frontend tests, TypeScript/Vite production build, cargo check, no-bundle executable build, executable existence check, and artifact upload before the cargo test gate was added. Expanded run 49356298928 failed at cargo test (2 passed, 1 failed): the IPv6 localhost acceptance test exposed an incorrect host_str comparison. Commit 0a9c448 now matches parsed URL Host variants and adds negative host tests. Latest desktop rerun 49357275448 is in progress after frontend tests and type/build checks.
- The executable artifact was produced by CI; no interactive desktop launch or clean-machine test is claimed.

### PR #11 — desktop workspace pages
- Stacked on PR #10 and synchronized with its latest head 0a9c448.
- Adds overview, generation, models, gallery, history, and settings navigation.
- Generation settings validate and persist locally; image execution remains disabled until a reviewed workflow mapping exists.
- Expanded Windows workflow 49357349755 is running on the synchronized branch; frontend tests and TypeScript/Vite build have passed, and Tauri compilation is in progress.

### PR #12 — model discovery
- Read-only local ComfyUI model discovery and path-safety checks.
- Latest Windows Python 3.11/3.12 CI passed 25 tests per version in run 49355500283.

### PR #13 — concurrent generations
- Stacked on PR #8 and synchronized with its current head.
- Latest Windows Python 3.11/3.12 CI passed 24 tests per version in run 49355325902.
- No live ComfyUI or GPU test.

## Not implemented or not validated

- Live ComfyUI connection and end-to-end generation on Windows 11.
- Successful RX 6650 XT inference with any backend.
- Desktop-triggered image generation.
- Persistent VRAM-aware queue, generation history, or model installation.
- Runtime process installation/lifecycle management.
- Windows installer or packaged release.
- Repository license selection.

## Integration sequence

1. Complete PR #11 Windows executable build and review its artifact.
2. Keep PR #11 dependent on PR #10; do not merge it before its base.
3. Review PRs #8, #9, #12, and #13 in dependency order; QA/maintainer controls all merges.
4. Perform live ComfyUI and physical RX 6650 XT validation before making inference-support claims.
