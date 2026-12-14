# Roadmap

A milestone is complete only when its acceptance criteria are met. Planned work is not counted as shipped behavior, and automated tests do not substitute for physical hardware validation.

## M0 — MVP definition <done>

- [x] Define the first Windows 11 image-generation journey.
- [x] Record the ComfyUI runtime boundary and local-only privacy expectations.

## M1 — ComfyUI runtime proof of concept <in progress>

- [x] Dependency-free local ComfyUI HTTP client and CLI.
- [x] API-format workflow submission, history polling, and image retrieval.
- [x] Loopback-only runtime URL policy.
- [x] Refuse HTTP redirects for runtime requests.
- [x] GET and POST redirect-target isolation regressions.
- [x] Windows Python 3.11/3.12 CI for the runtime baseline.
- [x] Prompt-ID and positive finite timeout validation.
- [x] JSON response content-type and history/output metadata validation.
- [x] Image content-type checks and atomic output writes with fsync and cleanup.
- [x] Explicit CLI Ctrl+C interruption through ComfyUI's global `/interrupt` endpoint (not prompt-specific).
- [x] Concurrent `generate()` request isolation coverage and history-request timeout capping.
- [ ] Bound HTTP JSON/image response sizes and validate image signatures (implemented in open PR #18; Windows Python 3.11/3.12 CI passed).
- [ ] Guard the global ComfyUI interrupt endpoint against ambiguous concurrent jobs (implemented in open PR #18; awaiting CI/review).
- [ ] Verify a live ComfyUI connection and one end-to-end image generation on a documented Windows 11 machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine.

## M2 — Hardware and backend capability layer

- [ ] Review and integrate PR #9 after its branch conflicts are resolved and its Windows implementation is revalidated.
- [ ] Verify CIM inventory and DXGI/PCI adapter mapping on physical Windows hardware.
- [ ] Validate the reference RX 6650 XT with a repeatable inference workflow.
- [ ] Keep detected hardware, backend prerequisites, runtime initialization, and validated inference distinct.
- [ ] Measure VRAM use during model load and image generation.

**Exit criteria:** users can see what is supported and why, without misleading compatibility claims.

## M3 — Windows desktop foundation

- [ ] Synchronize and integrate PR #10 after resolving conflicts and passing its full Windows desktop workflow.
- [ ] Validate native application launch and local ComfyUI discovery on Windows 11.
- [ ] Integrate PR #11 workspace pages only after its PR #10 dependency is integrated and its stack is revalidated.
- [ ] Keep generation controls visibly unavailable until settings map to a reviewed ComfyUI API workflow.

**Exit criteria:** the desktop can start and connect to local ComfyUI without claiming unimplemented generation features.

## M4 — Image-generation workflow

- [ ] Connect reviewed UI settings to a validated ComfyUI API workflow.
- [ ] Add a bounded queue and explicit progress/cancellation semantics.
- [ ] Save outputs and generation metadata.
- [ ] Browse and reproduce previous generations.

**Exit criteria:** reliable desktop image generation.

## M5 — Reliability and release

- [ ] Add repeatable diagnostics and benchmarks.
- [ ] Build a Windows installer/portable package and validate it on a clean machine.
- [ ] Complete user and contributor documentation.
- [ ] Select and add a repository license.

**Exit criteria:** reproducible Windows 11 installation with documented runtime requirements.

## Later

Model downloads, optional upscaling, advanced performance tuning, and Engine Battery System research remain deferred until the image-generation MVP is reliable. The Engine Battery System is research only; it is not implemented and must not be presented as a source of free compute or real API tokens.
