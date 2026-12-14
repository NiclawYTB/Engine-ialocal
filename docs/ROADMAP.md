# Roadmap

A milestone is complete only when its acceptance criteria are met and the behavior is validated. Planned work is not counted as shipped behavior.

## M0 — MVP definition <done>

- [x] Define the first Windows 11 user journey and local-only expectations.
- [x] Record the runtime boundary in an architecture decision.

## M1 — ComfyUI runtime proof of concept <in progress>

- [x] Implement the local ComfyUI HTTP client and CLI.
- [x] Submit API-format workflows, poll history, and retrieve outputs.
- [x] Pass Python unit tests on Windows CI.
- [ ] Verify a live ComfyUI connection and image generation on a documented Windows 11 machine.

## M2 — Hardware and backend capability layer

- [ ] Detect GPU and available memory.
- [ ] Represent detected, available, experimental, and validated states separately.
- [ ] Validate the reference RX 6650 XT with repeatable workflows.

## M3 — Windows desktop foundation <in progress>

- [x] Tauri 2 + React + TypeScript + Vite + Tailwind CSS foundation.
- [x] Real local ComfyUI status check through the existing CLI.
- [x] Loopback-only URL validation and explicit error states.
- [x] Overview, generation, models, gallery, history, and settings navigation.
- [x] Generation parameter form with validation and local persistence.
- [x] Honest empty states for features not connected to a data source.
- [x] Separate Vite and Vitest configuration.
- [x] Remove unused frontend icon imports that blocked TypeScript checking in PR #11.
- [x] Pass PR #11 frontend unit tests and TypeScript/Vite production build in Windows CI (run 49326575634, attempt 2).
- [x] Synchronize PR #11 with the latest PR #10 foundation branch without changing Tauri-owned source files.
- [x] Add a real Windows ICO resource and declare it in Tauri configuration on PR #10.
- [ ] Pass Tauri compilation and the expanded Windows executable build/artifact workflow on the synchronized PR #11 head.
- [ ] Verify native launch and clean-machine runtime discovery.
- [ ] Verify native launch and clean-machine runtime discovery.

**Exit criteria:** Windows desktop app starts reliably, connects to local ComfyUI, and guides the user through the actual supported workflow.

## M4 — Image-generation workflow

- [ ] Define and review a supported ComfyUI API workflow contract.
- [ ] Connect validated generation settings to workflow input nodes.
- [ ] Submit a workflow through a narrowly scoped local native operation.
- [ ] Show queued/running/succeeded/failed states and support cancellation.
- [ ] Save output images and generation metadata.
- [ ] Browse and reproduce previous generations.

**Exit criteria:** an image can be generated from the desktop and recovered after app restart.

## M5 — Models, history, and release

- [ ] Discover and safely import local checkpoints, LoRA, and VAE files.
- [ ] Persist model metadata, settings, generation history, and output references.
- [ ] Add monitoring only when real telemetry sources are available.
- [ ] Add repeatable diagnostics and benchmarks.
- [ ] Package and validate a Windows installer on a clean machine.

**Exit criteria:** reproducible Windows release with real local model and generation management.

## Later

Optional upscaling and LLM/token features after the image-generation MVP is reliable.
