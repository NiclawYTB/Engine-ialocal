# Roadmap

A milestone is complete only when its acceptance criteria are met and the status document is updated. Planned code is not counted as shipped behavior.

## M0 — MVP definition <done>

- [x] Define the first user journey and Windows 11 target.
- [x] Record the first runtime boundary in an architecture decision.
- [x] Define local-only connection and model/data privacy expectations.

**Exit criteria:** first workflow, architecture boundary, and privacy constraints documented.

## M1 — ComfyUI runtime proof of concept <in progress>

The reliability safeguards below are proposed in PR #8 and remain unchecked until they are merged into main.

- [x] Implement a dependency-free local ComfyUI HTTP client.
- [x] Add CLI commands for runtime status and API-format workflow execution.
- [x] Add history polling and image output retrieval.
- [x] Document Windows setup and API workflow export.
- [x] Pass automated unit tests on Windows with Python 3.11 and 3.12 on the original runtime baseline.
- [ ] Add explicit ComfyUI interruption on CLI Ctrl+C (ComfyUI's interrupt is global, not prompt-specific).
- [ ] Validate prompt IDs before building history routes.
- [ ] Reject non-finite and non-positive timeout/poll values.
- [ ] Validate JSON content types and history/output response structures.
- [ ] Validate image response content types before saving.
- [ ] Write downloaded image files atomically, flush them to disk, and clean up after failed writes.
- [x] Pass the expanded reliability follow-up tests on Windows CI after syncing PR #8 with main (run 49353851140; Python 3.11 and 3.12).
- [x] Pass POST redirect exfiltration regressions for 307/308 on Windows CI (PR #6, run 49299856266).
- [ ] Verify a live ComfyUI connection on Windows 11.
- [ ] Generate and save one image on a documented test machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine with predictable transport and response handling.

## M2 — Hardware and backend capability layer

The inventory and backend-prerequisite implementation is proposed in PR #9; its Windows CI passes, but the work remains unchecked until merge.

- [ ] Implement best-effort Windows GPU identity/vendor/driver, CPU, OS, and system RAM inventory (PR #9).
- [ ] Add standalone JSON hardware report and graceful unavailable-field handling (PR #9).
- [ ] Query dedicated VRAM capacity through DXGI when exact PCI vendor/device matching succeeds (proposed in PR #9; automated simulation only).
- [ ] Reject conflicting DXGI capacities for duplicate PCI IDs instead of choosing an arbitrary adapter.
- [ ] Expose separate prerequisite, experimental, runtime-initialization, and inference-validation fields for backend diagnostics.
- [ ] Detect candidate DirectML/Vulkan/ROCm-HIP/CPU prerequisites without claiming inference support (proposed in PR #9).
- [ ] Document backend constraints and the distinction between package detection and validated inference.
- [ ] Pass the expanded Windows hardware and full repository suite on Python 3.11 and 3.12 (27 tests per job; current PR run 49327409032 passed).
- [ ] Validate DXGI VRAM capacity and AMD driver detection on a real Windows 11 RX 6650 XT.
- [ ] Verify multi-adapter enumeration and PCI matching on physical hardware.
- [ ] Add current dedicated/shared GPU memory usage monitoring.
- [ ] Validate backend initialization, model loading, and image generation for the reference RX 6650 XT.
- [ ] Add safe, explicit out-of-memory handling and recovery guidance.

**Exit criteria:** users can see detected hardware and candidate prerequisites without misleading compatibility claims; real inference support requires a repeatable image-generation test.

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
