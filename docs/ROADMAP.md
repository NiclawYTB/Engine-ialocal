# Roadmap

A milestone is complete only when its acceptance criteria are met. Planned work is not counted as shipped behavior, and automated tests do not substitute for physical hardware validation.

## M0 — MVP definition <done>

- [x] Define the first Windows 11 image-generation journey.
- [x] Record the ComfyUI runtime boundary and local-only privacy expectations.

## M1 — ComfyUI runtime proof of concept <in progress>

- [x] Dependency-free local ComfyUI HTTP client and CLI.
- [x] API-format workflow submission, history polling, and image retrieval.
- [x] Loopback-only runtime URL policy and HTTP redirect refusal.
- [x] Prompt-ID, timeout, response metadata, and output validation.
- [x] Atomic output writes and explicit CLI interruption semantics.
- [x] Concurrent request isolation and bounded history-wait coverage.
- [x] Windows Python 3.11/3.12 unit-test workflow.
- [ ] Verify a live ComfyUI connection and one end-to-end image generation on a documented Windows 11 machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine.

## M2 — Hardware and backend capability layer

- [ ] Review and integrate PR #9 after its branch is reconciled with current main.
- [ ] Verify CIM inventory and DXGI/PCI adapter mapping on physical Windows hardware.
- [ ] Validate the reference RX 6650 XT with a repeatable inference workflow.
- [ ] Keep detected hardware, backend prerequisites, runtime initialization, and validated inference distinct.
- [ ] Measure VRAM use during model load and image generation.

**Exit criteria:** users can see what is supported and why, without misleading compatibility claims.

## M3 — Windows desktop foundation <in progress>

- [x] Implement the Tauri 2 + React desktop foundation in PR #10.
- [x] Keep native IPC narrowly scoped and restrict runtime URLs to loopback.
- [x] Synchronize PR #10 with main while preserving both histories.
- [x] Pass the complete Windows desktop workflow on the synchronized PR #10 head (run 49378079902; executable verified and artifact uploaded).
- [x] Add workspace navigation and locally persisted generation settings in PR #11.
- [x] Restore saved generation settings defensively and cover malformed persisted values with tests.
- [x] Implement dark/light appearance and live system theme following, with unit coverage for preference resolution.
- [x] Reconcile stacked PR #11 with the synchronized PR #10 base.
- [x] Pass the complete Windows desktop workflow after the light/system theme implementation (run 49413443587; frontend, TypeScript/Vite, Rust check/tests, Windows EXE build, verification, and artifact upload all passed).
- [ ] Commit a frontend dependency lockfile and migrate CI to `npm ci` for reproducible installs.
- [ ] Complete the current-head Windows workflow (run 49415196728; Python 3.11/3.12 workflow run 49415184327 already passed).
- [ ] Verify interactive native launch and local CLI discovery on a clean Windows 11 machine.
- [x] Keep generation execution unavailable until UI settings map to a reviewed ComfyUI API workflow.
- [ ] Integrate PR #10 before PR #11 only after maintainer review and explicit approval.

**Exit criteria:** the desktop starts and connects to local ComfyUI without claiming unimplemented generation features.

## M4 — Image-generation workflow

- [ ] Define and review a supported ComfyUI API workflow contract.
- [ ] Connect validated UI settings to workflow input nodes.
- [ ] Submit workflows through a narrowly scoped local native operation.
- [ ] Add progress, bounded queue, cancellation, and persistent output metadata.
- [ ] Browse and reproduce previous generations.

**Exit criteria:** reliable desktop image generation.

## M5 — Models, history, diagnostics, and release

- [ ] Integrate read-only local model discovery after independent QA.
- [ ] Add safe model import controls and persistent metadata.
- [ ] Persist generation history and output references.
- [ ] Add monitoring only when real telemetry sources are available.
- [ ] Add repeatable diagnostics and benchmarks.
- [ ] Package and validate a Windows installer on a clean machine.
- [ ] Select and add a repository license.

**Exit criteria:** reproducible Windows 11 installation with documented runtime requirements.

## Later

Optional upscaling and Engine Battery System research remain deferred until the image-generation MVP is reliable. The Engine Battery System is research only; it is not implemented and must not be presented as a source of free compute or real API tokens.
