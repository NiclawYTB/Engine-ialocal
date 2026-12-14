# Roadmap

This roadmap describes intended work. A milestone is complete only when its acceptance criteria are met and the status document is updated.

## M0 — MVP definition
- [ ] Define the first user journey and supported Windows versions.
- [ ] Record architecture decisions and runtime integration boundary.
- [ ] Define privacy, model storage, and error-handling expectations.

**Exit criteria:** architecture and MVP scope documented; no unsupported GPU claims.

## M1 — Image runtime proof of concept
- [ ] Evaluate local image-generation runtimes for Windows.
- [ ] Establish a reproducible install/start/health-check flow.
- [ ] Submit one prompt and save one generated image.
- [ ] Record exact GPU, driver, runtime, model, settings, and results.

**Exit criteria:** one end-to-end local generation flow works on a documented test machine.

## M2 — Hardware and backend capability layer
- [ ] Detect GPU and available memory.
- [ ] Represent backend availability and validation status separately.
- [ ] Handle missing dependencies and out-of-memory errors clearly.

**Exit criteria:** users can see what is supported and why, without misleading compatibility claims.

## M3 — Windows desktop foundation
- [ ] Create the desktop shell and app settings.
- [ ] Connect UI to the local orchestration/runtime layer.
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
- Model catalog improvements, optional upscaling, advanced performance tuning, and optional LLM/token features after the image MVP is stable.
