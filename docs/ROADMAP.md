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

## M3 — Windows desktop foundation

- [ ] Select the desktop framework after the runtime proof of concept.
- [ ] Create the desktop shell and app settings.
- [ ] Connect UI to the local runtime layer.
- [ ] Add clear startup, connection, and runtime error states.

**Exit criteria:** app can start, connect to the local runtime, and guide the user through setup.

## M3.5 — Model discovery foundation <in progress>

- [x] Add a read-only scanner for ComfyUI checkpoint, LoRA, VAE, ControlNet, and related model folders.
- [x] Recognize ComfyUI-supported weight extensions and legacy folder aliases.
- [x] Report missing directories, empty/unreadable files, and path-safety issues.
- [x] Add scanner unit tests and model-management documentation.
- [ ] Integrate discovery with persisted settings and the desktop UI.
- [ ] Add safe model metadata inspection and an explicitly user-confirmed download workflow.

**Exit criteria:** users can configure model locations, inspect a truthful local inventory, and understand file validation status.

## M3.5 — Model discovery foundation <in progress>

- [x] Read-only scan of ComfyUI weight files and recognized model categories.
- [x] Support ComfyUI weight extensions and legacy folder aliases.
- [x] Detect Diffusers directory bundles using `model_index.json`.
- [x] Bounded discovery of existing ComfyUI installations.
- [x] Expose a JSON-serializable read-only inventory for desktop IPC.
- [x] Add large-directory, symlink, Diffusers, discovery, and Windows path regression tests.
- [ ] Integrate discovery with persisted settings and the desktop UI (Agent 3).
- [ ] Add deep metadata/integrity validation without loading untrusted weights.

**Exit criteria:** users can locate ComfyUI installations and inspect a truthful local model inventory without modifying model files.

## M3.5 — Model discovery foundation <in progress>

- [x] Read-only scan of ComfyUI weight files and recognized model categories.
- [x] Support ComfyUI weight extensions and legacy folder aliases.
- [x] Detect Diffusers directory bundles using `model_index.json`.
- [x] Bounded discovery of existing ComfyUI installations.
- [x] Expose a JSON-serializable read-only inventory for desktop IPC.
- [x] Add large-directory, symlink, Diffusers, discovery, and Windows path regression tests.
- [ ] Integrate discovery with persisted settings and the desktop UI (Agent 3).
- [ ] Add deep metadata/integrity validation without loading untrusted weights.

**Exit criteria:** users can locate ComfyUI installations and inspect a truthful local model inventory without modifying model files.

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
