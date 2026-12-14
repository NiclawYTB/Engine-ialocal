# Roadmap

A milestone is complete only when its acceptance criteria are met. Planned code is not counted as shipped behavior.

## M0 — MVP definition <done>
- [x] Define the first user journey and Windows 11 target.
- [x] Record runtime boundary and local-only privacy constraints.

## M1 — ComfyUI runtime proof of concept <in progress>
- [x] Implement local ComfyUI HTTP client and CLI.
- [x] Add workflow submission, history polling, and image retrieval.
- [x] Add Windows unit-test CI for Python 3.11 and 3.12.
- [ ] Verify live ComfyUI connection on Windows 11.
- [ ] Generate and save one image on a documented test machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine.

## M2 — Hardware and backend capability layer
- [ ] Detect GPU and available memory.
- [ ] Represent backend availability and validation status separately.
- [ ] Handle missing dependencies and out-of-memory errors clearly.
- [ ] Validate the reference RX 6650 XT with a repeatable workflow.

## M3 — Windows desktop foundation <in progress>
- [x] Select Tauri 2 + React + TypeScript + Vite + Tailwind CSS.
- [x] Create Tauri host and React dashboard.
- [x] Add loopback-only connection check through existing Python CLI.
- [x] Mark unavailable features explicitly.
- [ ] Verify development desktop launch on Windows 11.
- [ ] Validate clean-machine runtime discovery and startup.

**Exit criteria:** app starts on Windows, connects to local runtime, and reports setup errors clearly.

## M4 — Image-generation workflow
- [ ] Positive and negative prompts.
- [ ] Generation settings and workflow mapping.
- [ ] Queue, progress, and cancellation.
- [ ] Save outputs and generation metadata.
- [ ] Browse and reproduce previous generations.

## M5 — Models, diagnostics, and release
- [ ] Model discovery/import and safe storage UX.
- [ ] GPU/CPU/RAM/VRAM monitoring backed by real measurements.
- [ ] Repeatable benchmarks and automated tests.
- [ ] Windows packaging and clean-machine validation.
- [ ] User and contributor documentation.

## Later
Optional upscaling, advanced performance tuning, and optional LLM/token features after the image MVP is stable.
