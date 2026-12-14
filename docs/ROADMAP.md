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
- [x] Regression tests proving GET and POST redirect targets are not contacted (PR #6, merged in main).
- [x] Windows Python 3.11/3.12 CI for the main runtime baseline.
- [ ] Integrate PR #8 runtime reliability safeguards after QA/maintainer approval (synchronized Windows CI run 49354130981 passed).
- [ ] Integrate PR #13 concurrent-generation coverage after PR #8 (branch synchronized; post-sync Windows CI run 49355135368 passed).
- [ ] Verify a live ComfyUI connection and one end-to-end image generation on a documented Windows 11 machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine.

## M2 — Hardware and backend capability layer

- [ ] Integrate PR #9 hardware inventory after QA review.
- [ ] Verify DXGI and PCI adapter mapping on physical Windows hardware.
- [ ] Validate the reference RX 6650 XT with a repeatable inference workflow.
- [ ] Keep detected hardware, backend prerequisites, runtime initialization, and validated inference distinct.

**Exit criteria:** users can see what is supported and why, without misleading compatibility claims.

## M3 — Windows desktop foundation <in progress>

- [x] PR #10 proposes a Tauri 2 host and React/TypeScript/Vite/Tailwind dashboard.
- [x] Add a loopback-only ComfyUI connection check through the installed Python CLI.
- [x] Expose only a narrow native IPC command; no arbitrary shell bridge.
- [ ] Pass the expanded PR #10 Windows workflow including frontend tests, TypeScript/Vite, `cargo check`, `cargo test`, executable build, and artifact verification.
- [ ] Keep PR #11 synchronized with the latest PR #10 head and pass its Desktop workflow.
- [ ] Verify a development desktop launch and clean-machine runtime discovery on Windows 11.

**Exit criteria:** the desktop can start, connect to the local runtime, and guide setup.

## M4 — Image-generation workflow

- [ ] Connect reviewed UI settings to a validated ComfyUI API workflow.
- [ ] Add queue, progress, and cancellation semantics.
- [ ] Save outputs and generation metadata.
- [ ] Browse and reproduce previous generations.

**Exit criteria:** reliable desktop image generation.

## M5 — Reliability and release

- [ ] Repeatable diagnostics and benchmarks.
- [ ] Windows installer/portable package and clean-machine validation.
- [ ] User and contributor documentation.
- [ ] Select and add a repository license.

**Exit criteria:** reproducible Windows 11 installation with documented runtime requirements.

## Later

Model downloads, optional upscaling, advanced performance tuning, and optional LLM/token features remain deferred until the image-generation MVP is reliable.
