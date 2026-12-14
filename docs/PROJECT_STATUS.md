# Project Status

> Last updated: 2026-12-14
> Status: Main contains the local ComfyUI runtime and redirect protections. Runtime reliability is proposed in PR #8; concurrent-generation follow-up is proposed in this stacked PR #13.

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

No GPU/backend combination is validated by the mainline runtime.

## PR #8 — runtime reliability (feat/runtime-reliability)

- Explicit ComfyUI interrupt request on CLI Ctrl+C; interrupt remains global, not prompt-specific.
- Prompt-ID and positive finite timeout validation.
- JSON response content-type and history/output metadata validation.
- Image content-type checks and atomic output writes with fsync and cleanup.
- Redirect blocking and GET/POST redirect-isolation tests retained from PR #6.
- Branch synchronized with main. Windows CI run 49353851140 passed on Python 3.11 and 3.12 after synchronization.
- The branch remains open and unmerged.

## PR #13 — concurrent generation follow-up (this branch)

- Retains PR #8 runtime validation and redirect protections.
- Adds two simultaneous generate() calls on one client and verifies prompt IDs, output bytes, and destination paths remain isolated using a local threaded HTTP server.
- Caps each history request timeout to the remaining generation wait budget. urllib socket timeout is not a strict wall-clock deadline for slow-drip responses.
- Tests connection errors, HTTP 503, and no automatic retry of POST /prompt.
- ComfyUI remains responsible for scheduling and VRAM contention; no bounded or VRAM-aware queue is implemented.
- ComfyUI /interrupt is global and cannot guarantee cancellation of one selected generation among concurrent jobs.
- This branch has been updated with the latest PR #8 code, including redirect blocking and bounded request timeouts. Fresh Windows CI is pending.

## Other open integration work

- PR #9: Windows hardware inventory and DXGI VRAM lookup. Automated Python 3.11/3.12 CI passed; no physical RX 6650 XT DXGI or inference test.
- PR #10: Tauri/React desktop foundation. Synchronized with main; desktop Windows workflow is being rerun.
- PR #11: desktop workspace pages, stacked on PR #10; synchronized with the current PR #10 base, fresh CI pending.
- PR #12: read-only local model discovery. Automated Python 3.11/3.12 CI passed.
- PR #13 depends on PR #8 and must not be merged before its base.

## Not implemented or not validated

- Live ComfyUI connection and end-to-end generation on a maintainer Windows 11 machine.
- Successful RX 6650 XT inference with any backend.
- Desktop-triggered image generation.
- VRAM-aware queue, per-generation cancellation, persistent history, or model installation.
- Runtime process installation/lifecycle management.
- Windows installer or packaged release.
- Repository license selection.

## Validation facts

- Main runtime baseline and PR #6 redirect tests passed Windows Python 3.11/3.12 CI.
- PR #8 synchronized Windows CI run 49353851140 passed Python 3.11/3.12.
- PR #13's prior CI run 49320102965 passed 22 tests per Python version before it inherited the latest PR #8 changes.
- No live ComfyUI, physical GPU, or RX 6650 XT inference validation is claimed.

## Next integration sequence

1. Pass full Windows Python 3.11/3.12 CI on this synchronized PR #13 head.
2. Keep PR #13 stacked until PR #8 is integrated by the maintainer.
3. Validate two workflows and cancellation semantics against a live ComfyUI server before making claims about runtime concurrency.
