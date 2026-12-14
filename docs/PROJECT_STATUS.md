# Project Status

> Last updated: 2026-12-14
> Status: Main HEAD is `54e6176` and contains the ComfyUI runtime reliability and redirect protection. PR #10 remains synchronized with main; its latest head is `a13c80f` (documentation and CI path-filter updates) and its latest Windows workflow 49416528461 is running. PR #11 remains stacked on PR #10. Both desktop PRs remain open, draft, and unmerged.

## Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Current main HEAD: `54e61762aa821d9e112c143494c7d9a4d0b44c47` (includes ComfyUI redirect hardening).
- PR #10 latest head: `a13c80f921ebfc5de2108300a2e71b39ba0a5cc4`; code head `e63c5e4` is synchronized with main. Its latest Windows workflow 49416528461 is in progress.
- Reference hardware: AMD Radeon RX 6650 XT, 8 GB VRAM

## Implemented on main

- Python package metadata and the `localai-engine` CLI entry point.
- Dependency-free ComfyUI HTTP client for status, API workflow submission, history polling, and image retrieval.
- Loopback-only ComfyUI URL policy and HTTP redirect refusal.
- Prompt-ID, timeout, JSON response, history/output metadata, and image content validation.
- Atomic output writes with fsync and cleanup.
- Explicit CLI Ctrl+C interruption through ComfyUI's global `/interrupt` endpoint (not prompt-specific).
- Concurrent generation request isolation and history wait-budget safeguards.
- Windows Python 3.11/3.12 unit-test workflow.
- Current README project vision and Engine Battery System research-only notes.

## PR #10 — desktop foundation (open, not merged)

- Tauri 2 host and React/TypeScript/Vite/Tailwind dashboard.
- Narrow `check_runtime` IPC command invokes the existing CLI without a shell.
- Loopback URL validation in frontend and native host.
- Native CLI prerequisite is documented: the installed `localai-engine` executable must be visible on the desktop process PATH.
- GPU telemetry, generation, queue, models, gallery, and history remain unavailable rather than simulated.
- Branch history includes current main commit `54e6176`; the latest PR #10 changes are documentation and workflow path-filter updates only.
- Synchronized-head Windows desktop workflow run 49378079902 passed all frontend, TypeScript/Vite, Rust, EXE build, EXE verification, and artifact upload steps. Artifact: `localai-engine-desktop-windows-x64` (2,714,667 bytes; SHA-256 `a324fffe890f95d917f8d8fa2bda9bdc9b522329852cfd7193b378e7db0b84da`).

## PR #11 — desktop workspace pages (open, stacked on PR #10)

- Adds overview, generation settings, models, gallery, history, and settings pages.
- Appearance preferences now support dark, light, and live system-following modes; the resolved theme is applied to the document and the light palette is implemented in CSS.
- Generation settings are validated and saved locally. Persisted values are restored defensively; malformed or stale values fall back to safe defaults.
- Models, gallery, and history remain explicit empty states.
- Generation execution remains disabled until a reviewed mapping to a ComfyUI API workflow exists.
- Branch now includes the synchronized PR #10 head `e63c5e4` as a merge parent; PR #11 remains based on `feat/desktop-foundation`.
- Corrected synchronized-head Windows desktop workflow run 49378226208 passed all frontend, TypeScript/Vite, Rust, EXE build, EXE verification, and artifact upload steps. Artifact: `localai-engine-desktop-windows-x64` (2,717,244 bytes; SHA-256 `51bc32a9085c63c5b20f0d72f81df0ea83ba9b505708f277936f69965587be15`). The latest theme-update Windows workflow run 49413443587 passed all frontend, TypeScript/Vite, Rust check/tests, Windows executable build, executable verification, and artifact upload steps. Artifact: `localai-engine-desktop-windows-x64` (2,718,390 bytes; SHA-256 `852a7a9516b3f63d7e138ef1956cce579a72b20cfe20e8703539eb7e9e62deb9`).

## Other open pull requests

- **PR #9:** Windows hardware inventory and AMD backend discovery. Physical RX 6650 XT DXGI and inference validation remain outstanding.
- **PR #12:** read-only local model discovery. It remains separate from the desktop PRs.

## Not implemented or not validated

- Native desktop launch and clean-machine runtime discovery on Windows 11.
- Live ComfyUI end-to-end generation from the desktop.
- Successful RX 6650 XT inference with any backend.
- Desktop-triggered image generation, persistent generation history, or model installation/import.
- VRAM-aware queue, per-generation cancellation, and real GPU telemetry.
- Windows installer or packaged release.
- Engine Battery System; research only, not implemented.
- Repository license selection.

## Validation facts

- PR #10 code head `e63c5e4` passed Windows desktop workflow run 49378079902, including executable verification and artifact upload. The later docs/workflow-only head `d52cf50` has a fresh Windows workflow 49416348740 in progress.
- PR #11 corrected-head Windows desktop workflow run 49378226208 completed successfully, including executable verification and artifact upload. The later light/system theme commits passed Windows workflow run 49413443587, including frontend tests, TypeScript/Vite, Rust check/tests, Windows EXE build, verification, and artifact upload. Artifact: `localai-engine-desktop-windows-x64` (2,718,390 bytes; SHA-256 `852a7a9516b3f63d7e138ef1956cce579a72b20cfe20e8703539eb7e9e62deb9`).
- These CI runs validate compilation and automated tests only. They do not prove interactive Windows launch, clean-machine operation, live ComfyUI inference, or GPU compatibility.
- No physical RX 6650 XT inference or benchmark is claimed.

## Next integration sequence

1. Commit a frontend dependency lockfile and migrate CI from `npm install` to `npm ci`.
2. Validate interactive native launch and local CLI discovery on a clean Windows 11 machine.
3. Keep generation execution disabled until UI settings map to a reviewed ComfyUI API workflow.
