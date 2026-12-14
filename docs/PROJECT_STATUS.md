# Project Status

> Last updated: 2026-12-14
> Status: Main HEAD is `54e6176`. PR #10 contains the Tauri 2 + React desktop foundation and has a successful Windows CI run on its current code head; PR #11 remains stacked on PR #10. Both are open, draft, and unmerged.

## Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Main synchronization point for desktop work: `54e61762aa821d9e112c143494c7d9a4d0b44c47`
- Reference hardware: AMD Radeon RX 6650 XT, 8 GB VRAM
- Contributor instructions: AGENTS.md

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

## Open pull requests

- **PR #9 — Windows hardware inventory and AMD backend discovery:** best-effort Windows inventory and conservative backend prerequisite reporting. Windows CI passed previously; physical RX 6650 XT DXGI and inference validation remain outstanding.
- **PR #10 — Tauri 2 + React desktop foundation:** adds the native host, frontend foundation, loopback validation, and Windows desktop workflow. Branch head `e63c5e4` is synchronized with current `main` (`54e6176`). Windows desktop workflow run 49378079902 passed all steps, including EXE verification and artifact upload. The artifact is 2,714,667 bytes with SHA-256 `a324fffe890f95d917f8d8fa2bda9bdc9b522329852cfd7193b378e7db0b84da`.
- **PR #11 — desktop workspace pages:** adds overview, generation settings, models, gallery, history, and settings pages. It remains stacked on PR #10. Generation execution is intentionally disabled; settings are local-only. See the current PR #11 branch status for its latest workflow and theme validation.
- **PR #12 — read-only local model discovery:** scans local ComfyUI model folders without modifying model files. Windows CI passed previously; synchronization with current main remains separate work.

## Not implemented or not validated

- Native desktop launch and clean-machine runtime discovery on Windows 11.
- Live ComfyUI end-to-end generation from the desktop.
- Successful RX 6650 XT inference with any backend.
- Desktop-triggered image generation, persistent generation history, or a functioning model import workflow.
- VRAM-aware queue, per-generation cancellation, and real GPU telemetry.
- Windows installer or packaged release.
- Engine Battery System; research only, not implemented.
- Repository license selection.

## Validation facts

- PR #10 code head `e63c5e4` passed Windows desktop workflow run 49378079902, including frontend tests, TypeScript/Vite, Rust check/tests, EXE build, EXE verification, and artifact upload. Its Python workflow run 49378080196 also passed.
- The frontend package currently has no committed `package-lock.json`; CI uses `npm install`, so dependency resolution is not locked for fully reproducible installs. This should be fixed before a release-quality merge.
- These CI runs validate compilation and automated tests only. They do not prove interactive Windows launch, clean-machine operation, live ComfyUI inference, or GPU compatibility.
- No physical RX 6650 XT inference or benchmark is claimed.

## Next integration sequence

1. Add and commit a frontend dependency lockfile, then switch CI to `npm ci`.
2. Validate native launch and local CLI discovery on a clean Windows 11 machine.
3. Reconcile and revalidate the stacked PR #11 after any PR #10 changes.
4. Keep generation execution disabled until UI settings map to a reviewed ComfyUI API workflow.
5. Validate live ComfyUI generation and the reference GPU independently before making compatibility claims.
