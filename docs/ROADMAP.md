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
- [x] Pass automated unit tests on Windows with Python 3.11 and 3.12.
- [ ] Verify a live ComfyUI connection on Windows 11.
- [ ] Generate and save one image on a documented test machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine.

## M2 — Hardware and backend capability layer

- [ ] Detect GPU and available memory.
- [ ] Represent backend availability and validation status separately.
- [ ] Handle missing dependencies and out-of-memory errors clearly.
- [ ] Validate the reference RX 6650 XT with a repeatable workflow.

**Exit criteria:** users can see what is supported and why, without misleading compatibility claims.

## M3 — Windows desktop foundation <in progress>

- [x] Select Tauri 2 + React + TypeScript + Vite + Tailwind CSS.
- [x] Create the Tauri desktop host and React dashboard.
- [x] Add a loopback-only connection check through the existing Python CLI.
- [x] Add clear unavailable states for features not yet connected.
- [x] Separate Vite and Vitest configuration to avoid duplicate Vite type identities.
- [ ] Pass frontend tests, TypeScript production build, and Tauri compilation in Windows CI.
- [ ] Verify a development desktop launch on Windows 11.
- [ ] Validate clean-machine runtime discovery and desktop startup.
- [ ] Add a reviewed npm lockfile and switch CI to `npm ci`.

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


### Windows desktop resource follow-up — 2026-12-14

- [x] Add a valid Windows ICO resource and declare it in Tauri bundle configuration.
- [x] Extend Windows CI to run a no-bundle Tauri build, verify the expected executable, and upload it as a workflow artifact.
- [ ] Verify the Windows CI run completes successfully, including `cargo check` and executable production.
- [ ] Launch the built application on Windows 11 and verify required WebView2/runtime dependencies.

The icon fix removes the missing-resource configuration gap; it does not complete desktop packaging or release validation.
