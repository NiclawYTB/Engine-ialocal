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
- [ ] Integrate PR #13 concurrency and bounded history-request timeout coverage after PR #8 (post-sync Windows CI passed in run 49355135368).
- [ ] Verify a live ComfyUI connection and one end-to-end image generation on a documented Windows 11 machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine.

## M2 — Hardware and backend capability layer

- [ ] Integrate PR #9 hardware inventory after QA review.
- [ ] Verify DXGI and PCI adapter mapping on physical Windows hardware.
- [ ] Validate the reference RX 6650 XT with a repeatable inference workflow.
- [ ] Keep detected hardware, backend prerequisites, runtime initialization, and validated inference distinct.

**Exit criteria:** users can see what is supported and why, without misleading compatibility claims.

## M3 — Windows desktop foundation

- [ ] Integrate PR #10 foundation after complete Windows desktop CI.
- [ ] Integrate PR #11 workspace pages after PR #10 and its own CI are validated.
- [ ] Verify native launch and clean-machine runtime discovery on Windows 11.

**Exit criteria:** the desktop can start and connect to local ComfyUI without claiming unimplemented generation features.

## M4 — Image-generation workflow

- [ ] Connect reviewed UI settings to a validated ComfyUI API workflow.
- [ ] Add a bounded queue and explicit progress/cancellation semantics.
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
