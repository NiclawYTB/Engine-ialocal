# Roadmap

A milestone is complete only when its acceptance criteria are met and the status document is updated. Planned work is not counted as shipped behavior.

## M0 — MVP definition <done>

- [x] Define the first Windows 11 image-generation journey.
- [x] Record the ComfyUI runtime boundary and local-only privacy expectations.

## M1 — ComfyUI runtime proof of concept <in progress>

- [x] Local ComfyUI HTTP client and CLI.
- [x] API workflow submission, history polling, and image retrieval.
- [x] Loopback-only URLs and HTTP redirect refusal.
- [ ] Integrate PR #8 reliability and PR #13 concurrency after QA/maintainer approval.
- [ ] Validate live ComfyUI generation on Windows 11.

## M2 — Hardware and backend capability layer

- [ ] Integrate PR #9 after QA review.
- [ ] Validate DXGI/PCI mapping on physical Windows hardware.
- [ ] Validate RX 6650 XT inference with a repeatable workflow.

## M3 — Windows desktop foundation <in progress>

- [x] PR #10 Tauri/React foundation and local runtime status IPC.
- [x] PR #10 initial Windows workflow produced and uploaded the no-bundle executable (run 49354186043).
- [ ] Pass the expanded PR #10 workflow including cargo test (run 49356298928 in progress).
- [x] PR #11 workspace navigation and generation settings form.
- [x] PR #11 initial frontend tests, TypeScript/Vite build, cargo check, and executable artifact passed (run 49354579552; before cargo test was added).
- [ ] Pass the expanded PR #11 workflow including cargo test and executable verification (run 49356448242 in progress).
- [x] Preserve the native cargo test gate from the PR #10 workflow in PR #11; both branches now have the same desktop workflow file.
- [ ] Verify native launch and clean-machine runtime discovery on Windows 11.

## M4 — Image-generation workflow

- [ ] Define and review a supported ComfyUI API workflow contract.
- [ ] Connect validated generation settings to workflow input nodes.
- [ ] Submit workflows through a narrowly scoped local native operation.
- [ ] Add progress, queue, cancellation, and persistent output metadata.
- [ ] Browse and reproduce previous generations.

## M5 — Models, history, and release

- [ ] Integrate read-only local model discovery and later safe import controls.
- [ ] Persist model metadata, settings, generation history, and output references.
- [ ] Add monitoring only when real telemetry sources are available.
- [ ] Add repeatable diagnostics and benchmarks.
- [ ] Package and validate a Windows installer on a clean machine.

## Later

Optional upscaling and LLM/token features after the image-generation MVP is reliable.
