# Project Status

> Last updated: 2026-12-14
> Status: Main contains the ComfyUI runtime reliability work and current project README. The desktop foundation is being prepared in PR #10; PR #11 remains stacked on it. Neither desktop PR is merged.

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
- **PR #10 — Tauri 2 + React desktop foundation:** adds the native host, frontend foundation, loopback validation, and Windows desktop workflow. The branch is being synchronized with current main while preserving the existing PR history. Latest pre-synchronization Windows desktop workflow passed (run 49357832587); a fresh run is required after synchronization.
- **PR #11 — desktop workspace pages:** adds overview, generation settings, models, gallery, history, and settings pages. It remains stacked on PR #10. Generation execution is intentionally disabled; settings are local-only. Latest pre-correction Windows desktop workflow passed (run 49357917244); a fresh run is required after the corrective changes and synchronization.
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

- The latest observed pre-correction PR #10 Windows desktop workflow (run 49357832587) completed successfully.
- The latest observed pre-correction PR #11 Windows desktop workflow (run 49357917244) completed successfully.
- These CI runs validate compilation and automated tests only. They do not prove interactive Windows launch, clean-machine operation, live ComfyUI inference, or GPU compatibility.
- No physical RX 6650 XT inference or benchmark is claimed.

## Next integration sequence

1. Reconcile PR #10 with current main and pass its full Windows desktop workflow.
2. Reconcile stacked PR #11 with the synchronized PR #10 branch and pass the same workflow.
3. Validate native launch and local CLI discovery on a clean Windows 11 machine.
4. Keep generation execution disabled until UI settings map to a reviewed ComfyUI API workflow.
5. Validate live ComfyUI generation and the reference GPU independently before making compatibility claims.
