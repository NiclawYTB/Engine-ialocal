# Project Status

> Last updated: 2026-12-14  
> Status: Repository initialized; implementation not started.

## 1. Repository snapshot

- Repository: `NiclawYTB/Engine-ialocal`
- Visibility: Public
- Default branch: `main`
- Current baseline at status creation: initial commit containing only a short `README.md`.
- No application source code, dependency manifests, automated tests, CI workflows, releases, or pull requests were present when this status document was prepared.
- `AGENTS.md` defines the permanent contribution and continuity rules.

This is a factual snapshot, not a claim that the product is already functional.

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The first reference GPU is AMD Radeon RX 6650 XT (8 GB VRAM).

The first milestone is a dependable image-generation workflow, not a broad multi-modal AI platform.

## 3. Implemented

- [x] Public GitHub repository created.
- [x] Initial README placeholder.
- [x] Agent contribution rules documented in `AGENTS.md`.
- [x] Project status tracking started.

## 4. Not implemented yet

- [ ] Desktop application / user interface.
- [ ] Local orchestration service.
- [ ] Image-generation runtime integration.
- [ ] GPU/backend detection and capability reporting.
- [ ] Model management and storage.
- [ ] Generation queue, progress, and cancellation.
- [ ] Image history and settings persistence.
- [ ] Benchmarks and monitoring.
- [ ] Automated tests and CI.
- [ ] Windows packaging / installer.

## 5. Technical decisions and open questions

Current direction to evaluate, not yet implemented:
- Tauri 2 + React + TypeScript for the Windows desktop UI.
- Python + FastAPI for local orchestration if a separate service proves useful.
- ComfyUI as the first image-generation runtime integration.
- SQLite for local metadata and history.

Backend compatibility for the RX 6650 XT is **unverified in this repository**. DirectML, Vulkan, and other Windows options require practical validation. Do not claim ROCm/HIP support without successful tests on the exact GPU and software stack.

## 6. Immediate next milestones

1. **M0 — Define the MVP:** confirm the simplest architecture and user flow; document the decision.
2. **M1 — Runtime proof of concept:** launch or connect to a local image runtime and generate one image on a supported test setup.
3. **M2 — Hardware capability layer:** detect GPU/VRAM, report backend status honestly, and handle unsupported configurations.
4. **M3 — Desktop shell:** create the Windows UI and connect it to the local runtime.
5. **M4 — Core user workflow:** queue, progress, cancellation, output gallery, and reproducible generation settings.
6. **M5 — Reliability:** tests, diagnostics, benchmark protocol, and packaging.

## 7. Validation

- Repository metadata, root contents, branch list, recent commits, and pull-request list were inspected on 2026-12-14.
- No application tests or builds can be run yet because no application code or project manifests exist in the baseline.
- No RX 6650 XT hardware validation has been performed as part of this repository snapshot.

## 8. Next recommended task

Create a concise MVP architecture decision and a minimal runtime proof-of-concept plan. Before selecting a backend, compare the available Windows execution paths against the RX 6650 XT and document what can actually be tested. Keep the first implementation small: one local image-generation request from start to saved output.
