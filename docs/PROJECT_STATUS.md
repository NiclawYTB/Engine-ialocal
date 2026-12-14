# Project Status

> Last updated: 2026-12-14  
> Status: Initial Python runtime adapter implemented; automated tests pass; live ComfyUI and GPU validation pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The first implementation is on the feature branch feat/comfyui-runtime-poc. It has not been merged into main yet.

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The initial reference GPU is AMD Radeon RX 6650 XT with 8 GB VRAM.

The first user journey is intentionally narrow: start a local ComfyUI server, export a workflow in API format, submit it from LocalAI Engine, wait for completion, and save the generated image locally.

## 3. Implemented in the current feature branch

- [x] Python package metadata and CLI entry point.
- [x] Dependency-free ComfyUI HTTP client using Python standard library.
- [x] Local runtime status check using ComfyUI system information.
- [x] API-format workflow submission to ComfyUI.
- [x] Polling of workflow history until success or failure.
- [x] Retrieval of generated images through ComfyUI's view endpoint.
- [x] Loopback-only URL policy to avoid sending local workflows to remote hosts.
- [x] Unit tests covering URL restrictions, submission, workflow errors, completion polling, and image saving.
- [x] Windows GitHub Actions workflow for Python 3.11 and 3.12.
- [x] Setup guide, architecture overview, runtime decision record, and GPU compatibility matrix.

These are implemented code paths and documentation, not proof of a successful generation on the target GPU.

## 4. Not implemented yet

- [ ] Successful live ComfyUI connection verified on a maintainer machine.
- [ ] Successful end-to-end image generation verified on RX 6650 XT.
- [ ] GPU/backend detection owned by LocalAI Engine.
- [ ] Desktop application / user interface.
- [ ] Runtime process installation and lifecycle management.
- [ ] Model manager and model storage UX.
- [ ] Persistent generation queue, history, and settings.
- [ ] Benchmarking and performance monitoring.
- [ ] Windows installer / packaged release.
- [ ] Repository license selection.

## 5. Architecture decisions

- Python core with a small ComfyUI adapter for the first runtime proof of concept.
- Python standard library only for the initial client; no extra HTTP dependency.
- ComfyUI API-format workflow JSON is the initial generation contract.
- The adapter only accepts loopback server URLs.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md and docs/adr/0001-comfyui-runtime.md.

## 6. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported until tested. See docs/GPU_COMPATIBILITY.md for the required evidence.

## 7. Validation performed

- Repository instructions, status, roadmap, README, source tree, branches, commits, pull requests, and issues were inspected before implementation.
- GitHub Actions run 49295222776 completed successfully on Windows for Python 3.11 and Python 3.12; package installation and all unit tests passed in both jobs.
- No live ComfyUI server was available for integration testing.
- No RX 6650 XT generation or performance test has been performed.

## 8. Next recommended task

Install and start ComfyUI on a Windows 11 machine and validate the CLI against a minimal API-format workflow. Record the exact GPU, driver, ComfyUI version, backend, model, image settings, and output before updating the compatibility matrix.

## Desktop foundation — feat/desktop-foundation

The current desktop branch adds a Tauri 2 host and a React + TypeScript + Vite + Tailwind CSS dashboard. Its only connected action is a local ComfyUI status check through the existing `localai-engine status` CLI, invoked through a narrowly scoped Tauri command. The URL is restricted to loopback addresses in both UI and native code.

The desktop work does not modify the Python runtime or GPU modules. Generation, model management, queue, gallery, history, monitoring, and Windows packaging remain unimplemented.

### Desktop build investigation — 2026-12-14

- Diagnosed the Windows CI failure in PR #10: `vite.config.ts` imported `defineConfig` from `vitest/config` while registering plugins built against the root Vite installation. The installed dependency tree exposed a second Vite type identity under `vitest/node_modules/vite`, causing incompatible `UserConfig` and `PluginOption` types during TypeScript checking.
- Split the configurations: `vite.config.ts` now uses Vite's own `defineConfig` for frontend plugins and dev-server settings; `vitest.config.ts` owns the Vitest-only test options without loading those Vite plugins.
- Added the Vitest config to TypeScript checking and to the desktop workflow path filters.
- Validation is pending a fresh Windows Actions run. No local npm or Rust build is claimed.
- The branch currently has no tracked `package-lock.json`; the workflow therefore still uses `npm install`. A reproducible lockfile and `npm ci` migration remain outstanding rather than fabricating a lockfile without a successful dependency resolution.

Repository state correction: PR #2 has since merged the Python runtime into main. PR #6 (redirect hardening) remains open. PR #7's history-status validation was merged into `feat/comfyui-runtime-poc`, not into main, and must not be counted as a mainline feature until separately integrated.

Next desktop task: verify the split configuration in Windows CI, then add a generated and reviewed npm lockfile so clean installs can use `npm ci`.


### Windows Tauri icon repair — 2026-12-14

- Added `src-tauri/icons/icon.ico`, a real 32×32, 32-bit RGBA Windows ICO image with an AND transparency mask.
- Declared the resource under `bundle.icon` in `src-tauri/tauri.conf.json`. Bundling remains disabled; this is not an installer or packaged release.
- `src-tauri/build.rs` remains the standard `tauri_build::build()` entry point. No custom Windows resource embedding was present or needed for this icon configuration.
- Extended the Windows desktop workflow to run `cargo check`, execute `tauri build --no-bundle`, assert that `src-tauri/target/release/localai-engine-desktop.exe` exists, and upload that executable as an Actions artifact.
- The new Windows Actions validation is pending. No local Windows build, executable launch, or clean-machine dependency validation has been performed in this session.
