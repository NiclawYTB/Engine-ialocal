# Roadmap

A milestone is complete only when its acceptance criteria are met and the status document is updated. Planned code is not counted as shipped behavior. Checkmarks below describe the state of the branch containing this document; proposals are explicitly labeled and are not shipped on `main`.

## M0 — MVP definition <done>

- [x] Define the first user journey and Windows 11 target.
- [x] Record the first runtime boundary in an architecture decision.
- [x] Define local-only connection and model/data privacy expectations.

**Exit criteria:** first workflow, architecture boundary, and privacy constraints documented.

## M1 — ComfyUI runtime proof of concept <in progress>

- [x] Implement a dependency-free local ComfyUI HTTP client.
- [x] Add CLI commands for runtime status and API-format workflow execution.
- [x] Add history polling and image output retrieval.
- [x] Restrict runtime URLs to loopback addresses.
- [x] Refuse HTTP redirects for all runtime requests (PR #6 merged into main at `78314e1`).
- [x] Add GET and POST redirect-target regression tests (PR #6; Windows CI passed).
- [x] Document Windows setup and API workflow export.
- [x] Pass automated unit tests on Windows with Python 3.11 and 3.12 for the main runtime baseline.
- [ ] Bring history-status validation from PR #7 onto main; PR #7's change remains on a non-main branch.
- [ ] Verify a live ComfyUI connection on Windows 11.
- [ ] Generate and save one image on a documented test machine.

**Exit criteria:** one end-to-end local image generation flow works on a documented machine.

## M1.5 — Runtime reliability proposal (PR #8; not merged)

- [ ] Add explicit CLI cancellation handling through ComfyUI's global interrupt endpoint.
- [ ] Validate prompt IDs and reject invalid timeout values.
- [ ] Validate JSON, history, output metadata, and image content types.
- [ ] Save downloaded images atomically and clean up failed writes.
- [ ] Pass the full Windows Python 3.11/3.12 suite on the current PR head.

The current PR #8 head has passing Windows checks, but these safeguards are not part of `main` until the PR is reviewed and merged. ComfyUI's interrupt endpoint is global, not scoped to one LocalAI Engine prompt.

## M2 — Hardware and backend capability layer <in progress>

- [ ] Detect GPU identity and available memory.
- [ ] Represent backend prerequisites separately from validated inference support.
- [ ] Handle missing dependencies and out-of-memory errors clearly.
- [ ] Validate the reference RX 6650 XT with a repeatable end-to-end workflow.

PR #9 proposes hardware inventory and AMD backend prerequisite reporting. Its CI uses simulated/test environments and does not prove physical RX 6650 XT inference.

**Exit criteria:** users can see what is detected, what prerequisites are present, and what has actually been validated.

## M3 — Windows desktop foundation <in progress>

- [ ] Establish the Tauri 2 + React desktop shell (proposed in PR #10; Windows build pending).
- [ ] Connect the desktop to the local runtime and verify startup/connection/error states.
- [ ] Integrate the generation workspace pages (proposed in stacked PR #11; desktop CI pending).
- [ ] Keep generation submission disabled until a real runtime submission path exists.

**Exit criteria:** the desktop can launch, connect to the local runtime, and guide the user through setup without presenting placeholder actions as functional.

## M3.5 — Model discovery proposal (PR #12; not merged) <in progress>

- [x] Add a read-only scanner for ComfyUI weight files and recognized model categories.
- [x] Match ComfyUI's supported weight extensions and legacy folder aliases.
- [x] Recognize Diffusers folder bundles using `model_index.json`.
- [x] Reject model files and Diffusers marker symlinks that resolve outside configured roots.
- [x] Discover existing ComfyUI installations using bounded, non-executing local search.
- [x] Expose a JSON-serializable inventory for Desktop IPC.
- [x] Add Windows tests for large directories, malformed/unreadable files, symlinks, Diffusers, discovery, and Windows paths.
- [x] Pass Windows CI after external-marker-symlink hardening (run 49355481643; 25 tests on Python 3.11 and 3.12).
- [ ] Integrate discovery with persisted settings and Desktop UI.
- [ ] Add deeper metadata/integrity inspection without loading untrusted weights.

**Exit criteria:** users can locate ComfyUI installations and inspect a truthful local model inventory without modifying model files.

## M4 — Image-generation workflow

- [ ] Prompt and generation settings connected to the runtime.
- [ ] Queue, progress, and cancellation with per-generation state.
- [ ] Save outputs and generation metadata.
- [ ] Browse and reproduce previous generations.

**Exit criteria:** reliable core image-generation workflow.

## M5 — Reliability and release

- [ ] Automated tests and CI across supported components.
- [ ] Diagnostics and repeatable benchmarks.
- [ ] Windows installer / packaged release and clean-machine validation.
- [ ] User and contributor documentation.

**Exit criteria:** reproducible build and documented installation on Windows 11.

## Later

Model catalog improvements, optional upscaling, advanced performance tuning, and optional LLM/token features after the image MVP is stable.
