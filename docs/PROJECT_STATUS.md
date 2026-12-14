# Project Status

> Last updated: 2026-12-15
> Status: The ComfyUI runtime reliability and concurrent-request safeguards and the refreshed project README are merged into main. Hardware inventory, desktop UI, and model discovery remain in open pull requests.

## Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Main HEAD at this update: 54e61762aa821d9e112c143494c7d9a4d0b44c47
- Reference hardware: AMD Radeon RX 6650 XT, 8 GB VRAM
- Contributor instructions: AGENTS.md

## Implemented on main

- Python package metadata and the `localai-engine` CLI entry point.
- Dependency-free ComfyUI HTTP client for status, API workflow submission, history polling, and image retrieval.
- Loopback-only ComfyUI URL policy.
- HTTP redirects rejected for runtime requests, including GET and POST workflow submission.
- Prompt-ID and positive finite timeout validation.
- JSON response content-type and history/output metadata validation.
- Image content-type checks and atomic output writes with fsync and cleanup.
- Explicit CLI Ctrl+C interruption through ComfyUI's global `/interrupt` endpoint. This is not prompt-specific.
- Concurrent `generate()` request isolation tests for prompt IDs, output bytes, and destination paths.
- History request timeouts capped to the remaining generation wait budget. urllib socket timeouts are not strict wall-clock deadlines for slow-drip responses.
- Windows Python 3.11/3.12 unit-test workflow.
- README project vision, current feature-state, and Engine Battery System research-only documentation (PR #14).
- Setup, architecture, and GPU compatibility documentation.

## Open pull requests

- **PR #9 — Windows hardware inventory and AMD backend discovery:** adds best-effort Windows CIM inventory, DXGI dedicated-memory lookup, PCI identity matching, and conservative backend prerequisite reporting. Windows CI passed (run 49354930906; 27 tests per Python version). Physical DXGI validation on the RX 6650 XT and inference validation have not been performed. The branch currently has merge conflicts with updated main and its documentation needs synchronization.
- **PR #10 — Tauri 2 + React desktop foundation:** adds the native host, frontend foundation, loopback validation, and Windows desktop workflow. Latest observed Windows desktop and Python workflows passed (runs 49357832587 and 49357832543). The branch currently has merge conflicts with updated main. Native interactive launch and clean-machine validation remain outstanding.
- **PR #11 — desktop workspace pages:** adds the generation settings workspace and navigation; generation execution remains deliberately disabled. It is stacked on PR #10 and its latest observed desktop workflow passed (run 49357917244). Keep it dependent on #10 until that foundation is integrated and the stack is revalidated against main.
- **PR #12 — read-only local model discovery:** scans local ComfyUI model folders without importing, executing, downloading, moving, or deleting model files. Windows CI passed (run 49355940918; 25 tests per Python version). The branch currently has merge conflicts with updated main.

- **PR #18 — ComfyUI HTTP response hardening and guarded cancellation:** adds configurable JSON/image response limits, image signature checks, actionable request logging, JSON serialization error handling, and a guard against global interruption when multiple generations are active on the same client. Windows Python 3.11/3.12 CI passed on run 49421601178 (29 tests per version); no live ComfyUI or GPU inference is claimed.

## Not implemented or not validated

- Live ComfyUI connection and end-to-end image generation on a maintainer Windows 11 machine.
- Successful RX 6650 XT inference with any backend.
- Desktop-triggered image generation.
- Bounded/VRAM-aware application queue and per-generation cancellation. ComfyUI's interrupt endpoint is global.
- Persistent generation history and a functioning model installation/import workflow.
- Runtime process installation/lifecycle management.
- Windows installer or packaged release.
- Repository license selection.
- Engine Battery System; research only, not implemented.

## Validation facts

- PR #8 runtime reliability safeguards were merged into main on 2026-12-14.
- PR #13 concurrent-request isolation and bounded history-wait coverage were merged into main on 2026-12-14.
- The latest observed open-PR workflows were successful at the time of this update. PR #14's README correction passed its Python workflow (run 49371210341) and was merged into main.
- No live ComfyUI server, physical RX 6650 XT DXGI query, GPU inference, or benchmark has been validated by these automated tests.

## Next integration sequence

1. Resolve and review PR #9's merge conflicts, then validate the inventory on real Windows hardware when available.
2. Synchronize PR #10 with main, rerun the complete Windows desktop workflow, and validate a native launch.
3. Revalidate stacked PR #11 after PR #10 is integrated.
4. Synchronize PR #12 with main and retain its read-only/symlink safety guarantees.
5. Run a live ComfyUI smoke test and one end-to-end generation on documented Windows 11 hardware before claiming GPU support.
