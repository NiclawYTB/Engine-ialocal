# Roadmap

A milestone is complete only when its acceptance criteria are met and the status document is updated. Planned code is not counted as shipped behavior.

## M0 — MVP definition <done>

- [x] Define the first user journey and Windows 11 target.
- [x] Record the first runtime boundary in an architecture decision.
- [x] Define local-only connection and model/data privacy expectations.

**Exit criteria:** first workflow, architecture boundary, and privacy constraints documented.

## M1 — ComfyUI runtime proof of concept <in progress>

- [x] Implement a dependency-free local ComfyUI HTTP client.
- [x] Add CLI commands for runtime status and API-format workflow execution.
- [x] Add history polling and image output retrieval.
- [x] Document Windows setup and API workflow export.
- [x] Pass automated unit tests on Windows with Python 3.11 and 3.12 on the original runtime baseline.
- [ ] Refuse HTTP redirects for all runtime requests (PR #6; Windows CI passed, awaiting review).
- [ ] Add and pass a regression test proving redirect targets are not contacted (PR #6).
- [ ] Add explicit ComfyUI interruption on CLI Ctrl+C (PR #8).
- [ ] Validate prompt IDs before building history routes (PR #8).
- [ ] Reject non-finite and non-positive timeout/poll values (PR #8).
- [ ] Write downloaded image files atomically and clean up failed temporary writes (PR #8).
- [ ] Verify a live ComfyUI connection on Windows 11.
- [ ] Generate and save one image on a documented test machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine with predictable transport and response handling.

## M2 — Hardware and backend capability layer

- [x] Implement best-effort GPU identity/vendor/driver, CPU, OS, and system RAM inventory on the hardware-detection branch.
- [x] Add a standalone JSON hardware report and graceful unavailable-field handling.
- [x] Document DirectML, Vulkan, ROCm/HIP, and CPU constraints without claiming inference support.
- [ ] Validate inventory on a real Windows 11 machine and RX 6650 XT.
- [ ] Implement reliable dedicated VRAM capacity and usage detection.
- [ ] Represent backend detection, initialization, experimental state, and validation status separately.
- [ ] Handle missing backend dependencies and out-of-memory errors clearly.
- [ ] Validate the reference RX 6650 XT with a repeatable workflow.

**Exit criteria:** users can see what is supported and why, without misleading compatibility claims.

## M3 — Windows desktop foundation

- [ ] Select the desktop framework after the runtime proof of concept.
- [ ] Create the desktop shell and app settings.
- [ ] Connect UI to the local runtime layer.
- [ ] Add clear startup, connection, and runtime error states.

**Exit criteria:** app can start, connect to the local runtime, and guide the user through setup.

## M4 — Image-generation workflow

- [ ] Prompt and generation settings.
- [ ] Queue, progress, and cancellation.
- [ ] Save outputs and generation metadata.
- [ ] Browse and reproduce previous generations.

**Exit criteria:** reliable core image-generation workflow.

## M5 — Reliability and release

- [ ] Automated tests and CI.
- [ ] Diagnostics and repeatable benchmarks.
- [ ] Windows installer / packaged release and clean-machine validation.
- [ ] User and contributor documentation.

**Exit criteria:** reproducible build and documented installation on Windows 11.

## Later

Model catalog improvements, optional upscaling, advanced performance tuning, and optional LLM/token features after the image MVP is stable.
