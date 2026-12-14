# Project Status

> Last updated: 2026-12-14
> Status: Main contains the local ComfyUI runtime and redirect protections. Desktop foundation PR #10 has passed its initial Windows executable workflow; its expanded Rust-test workflow and stacked workspace PR #11 are being validated.

## Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Main HEAD: 78314e12876910e1f7f2a8e37731d409a476d496
- Desktop foundation base: PR #10, latest head 1b332b0b04a5f42dfc0286ebe2a640e0c37c167c
- Desktop workspace branch: feat/desktop-workspace-pages
- Reference hardware: AMD Radeon RX 6650 XT, 8 GB VRAM

## Implemented on main

- Python package metadata and CLI entry point.
- Dependency-free ComfyUI HTTP client, CLI status, API workflow submission, history polling, and image retrieval.
- Loopback-only URL policy and HTTP redirect refusal for runtime requests.
- Windows Python 3.11/3.12 test workflow.

## PR #10 — desktop foundation (dependency)

- Tauri 2 host and React/TypeScript/Vite/Tailwind dashboard.
- Narrow check_runtime IPC command invokes the existing CLI without a shell.
- Loopback URL validation in frontend and native host.
- Synchronized with main; zero commits behind.
- Windows workflow 49354186043 passed frontend tests, TypeScript/Vite production build, cargo check, executable build, executable verification, and artifact upload before the cargo test step was added.
- Expanded workflow run 49356298928 includes cargo test; Tauri compilation is in progress.

## PR #11 — desktop workspace pages (this branch)

- Synchronized with latest PR #10 head 1b332b0; Git comparison reports zero commits behind the base.
- The Desktop workflow file matches PR #10 exactly, including the native Rust cargo test step; the stacked PR does not remove that gate.
- Adds overview, generation, models, gallery, history, and settings navigation.
- Generation form validates positive prompt, dimensions, steps, CFG scale, and optional seed.
- Generation settings persist locally and cannot be saved while invalid.
- Models, gallery, and history remain honest empty states.
- Image execution remains disabled because there is no reviewed mapping from the UI fields to a ComfyUI API workflow.
- Previous PR #11 run 49354579552 passed the older workflow, including executable artifact upload. Latest synchronized run 49356448242 includes cargo test and is in progress.

## Other open integration work

- PR #8: runtime reliability, synchronized with main; Windows Python 3.11/3.12 suite passed 21 tests per version.
- PR #9: hardware inventory; Windows Python 3.11/3.12 suite passed 27 tests per version; no physical GPU validation.
- PR #12: read-only model discovery; Windows Python 3.11/3.12 suite passed 25 tests per version.
- PR #13: concurrent generation follow-up stacked on PR #8; Windows Python 3.11/3.12 suite passed 24 tests per version.
- All remain open and unmerged.

## Not implemented or not validated

- Desktop-triggered image generation.
- Live ComfyUI end-to-end generation on Windows 11.
- Successful RX 6650 XT inference with any backend.
- VRAM-aware queue, persistent generation history, or model installation.
- Interactive native launch and clean-machine runtime discovery.
- Windows installer or packaged release.
- Repository license selection.

## Next integration sequence

1. Complete expanded PR #10 and PR #11 Windows workflows, including cargo test and executable artifact checks.
2. Keep PR #11 stacked until PR #10 is integrated by the maintainer.
3. Connect the generation form only after a reviewed ComfyUI workflow contract exists.
4. Validate live ComfyUI and physical RX 6650 XT behavior before claiming inference support.
