# Project Status

> Last updated: 2026-12-14
> Status: Main contains the ComfyUI runtime reliability work and current project README. PR #10 has been synchronized with current main. PR #11 has been reconciled with the updated PR #10 base; both remain open and unmerged.

## Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Main synchronization point: `54e61762aa821d9e112c143494c7d9a4d0b44c47`
- PR #10 synchronized head: `e63c5e4c7db962af30c03bb312db8bd1b1aaa96c`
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
- Branch history is synchronized with main commit `54e6176`; current head is `e63c5e4`.
- Pre-sync Windows desktop workflow run 49357832587 passed. A fresh workflow on the synchronized head is required.

## PR #11 — desktop workspace pages (open, stacked on PR #10)

- Adds overview, generation settings, models, gallery, history, and settings pages.
- Generation settings are validated and saved locally. Persisted values are restored defensively; malformed or stale values fall back to safe defaults.
- Models, gallery, and history remain explicit empty states.
- Generation execution remains disabled until a reviewed mapping to a ComfyUI API workflow exists.
- Branch now includes the synchronized PR #10 head `e63c5e4` as a merge parent; PR #11 remains based on `feat/desktop-foundation`.
- Pre-correction Windows desktop workflow run 49357917244 passed. A fresh workflow is required after these corrections.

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

- PR #10 pre-sync Windows desktop workflow run 49357832587 completed successfully.
- PR #11 pre-correction Windows desktop workflow run 49357917244 completed successfully.
- These CI runs validate compilation and automated tests only. They do not prove interactive Windows launch, clean-machine operation, live ComfyUI inference, or GPU compatibility.
- No physical RX 6650 XT inference or benchmark is claimed.

## Next integration sequence

1. Run the complete Windows desktop workflow on the synchronized PR #10 head.
2. Run the complete Windows desktop workflow on the corrected PR #11 head.
3. Validate native launch and local CLI discovery on a clean Windows 11 machine.
4. Keep generation execution disabled until UI settings map to a reviewed ComfyUI API workflow.
5. Integrate PR #10 before PR #11 only after maintainer review and explicit approval.
