# Roadmap

A milestone is complete only when its acceptance criteria are met and the status document is updated. Planned work is not counted as shipped behavior.

## M0 — MVP definition <done>

- [x] Define the first Windows 11 image-generation journey.
- [x] Record the ComfyUI runtime boundary and local-only privacy expectations.

## M1 — ComfyUI runtime proof of concept <in progress>

- [x] Dependency-free local ComfyUI HTTP client and CLI.
- [x] API-format workflow submission, history polling, and image retrieval.
- [x] Loopback-only runtime URL policy.
- [x] Refuse HTTP redirects for runtime requests.
- [x] GET and POST redirect-target isolation regressions (PR #6, merged in main).
- [x] Windows Python 3.11/3.12 CI for the main runtime baseline.
- [ ] Integrate PR #8 reliability safeguards after QA/maintainer approval.
- [ ] Integrate PR #13 concurrency coverage after PR #8.
- [ ] Verify a live ComfyUI connection and end-to-end generation on Windows 11.

## M2 — Hardware and backend capability layer

- [ ] Integrate PR #9 hardware inventory after QA review.
- [ ] Verify DXGI and PCI adapter mapping on physical Windows hardware.
- [ ] Validate the reference RX 6650 XT with a repeatable inference workflow.
- [ ] Keep detected hardware, backend prerequisites, runtime initialization, and validated inference distinct.

## M3 — Windows desktop foundation <in progress>

- [x] Tauri 2 host and React/TypeScript/Vite/Tailwind dashboard proposed in PR #10.
- [x] Loopback-only ComfyUI status check through the existing CLI.
- [x] Narrow native IPC command; no arbitrary shell bridge.
- [x] Pass PR #10 Windows frontend, TypeScript/Vite build, cargo check, no-bundle executable build, executable verification, and artifact upload (run 49354186043; before adding the native Rust test step).
- [ ] [ ] Fix and pass expanded PR #10 workflow including cargo test (run 49356298928 failed on IPv6 localhost validation; fix 0a9c448; rerun 49357275448 in progress).
- [x] PR #11 workspace navigation and locally persisted, validated generation settings.
- [ ] Pass expanded PR #11 workflow including cargo test and executable artifact verification (run 49357349755; frontend/type checks passed, Tauri compile in progress).
- [ ] Verify native launch and clean-machine runtime discovery on Windows 11.

**Exit criteria:** Windows desktop app starts reliably, connects to local ComfyUI, and guides the user through supported operations.

## M4 — Image-generation workflow

- [ ] Connect reviewed UI settings to a validated ComfyUI API workflow.
- [ ] Add queue, progress, and cancellation semantics.
- [ ] Save outputs and generation metadata.
- [ ] Browse and reproduce previous generations.

## M5 — Reliability and release

- [ ] Repeatable diagnostics and benchmarks.
- [ ] Windows installer/portable package and clean-machine validation.
- [ ] User and contributor documentation.
- [ ] Select and add a repository license.

## Later

Model downloads, optional upscaling, advanced performance tuning, and optional LLM/token features remain deferred until the image-generation MVP is reliable.
