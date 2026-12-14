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
- [x] Add explicit ComfyUI interruption on CLI Ctrl+C (ComfyUI's interrupt is global, not prompt-specific).
- [x] Validate prompt IDs before building history routes.
- [x] Reject non-finite and non-positive timeout/poll values.
- [x] Validate JSON content types and history/output response structures.
- [x] Validate image response content types before saving.
- [x] Write downloaded image files atomically, flush them to disk, and clean up after failed writes.
- [x] Pass the expanded reliability follow-up tests on Windows CI (Python 3.11 and 3.12, run 49300174483).
- [x] Pass POST redirect exfiltration regressions for 307/308 on Windows CI (PR #6, run 49299856266).
- [x] Verify two simultaneous generate calls preserve prompt and output isolation using a local HTTP test server.
- [x] Cap each history request's socket timeout by the remaining generation wait budget; urllib does not provide a strict wall-clock deadline for slow-drip responses.
- [x] Test connection errors, HTTP 503 responses, and non-retrying prompt submission.
- [x] Pass Windows CI run 49319212086 on Python 3.11 and 3.12 (22 tests per version).
- [ ] Add a bounded, VRAM-aware generation queue; ComfyUI scheduling is currently delegated to the server.
- [ ] Verify a live ComfyUI connection on Windows 11.
- [ ] Generate and save one image on a documented test machine.
- [ ] Validate cancellation with multiple prompts on a live ComfyUI server; /interrupt remains global and cannot target one prompt.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine with predictable transport and response handling.

## M2 — Hardware and backend capability layer

- [ ] Detect GPU and available memory.
- [ ] Represent backend availability and validation status separately.
- [ ] Handle missing dependencies and out-of-memory errors clearly.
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
- [ ] Windows packaging and clean-machine validation.
- [ ] User and contributor documentation.

**Exit criteria:** reproducible build and documented installation on Windows 11.

## Later

Model catalog improvements, optional upscaling, advanced performance tuning, and optional LLM/token features after the image MVP is stable.
