# Project Status

> Last updated: 2026-12-14  
> Status: Desktop workspace pages implemented; frontend import/type-check correction pushed to PR #11; full Windows CI and live ComfyUI/GPU validation pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Contributor instructions: AGENTS.md
- Desktop foundation: PR #10, branch feat/desktop-foundation
- Desktop workspace pages: stacked PR targeting feat/desktop-foundation, branch feat/desktop-workspace-pages

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation, with AMD Radeon RX 6650 XT 8 GB as the initial hardware validation target.

The current runtime integration uses a separately installed local ComfyUI server and the Python CLI. No GPU/backend is marked as validated.

## 3. Implemented Python runtime

- [x] Dependency-free ComfyUI HTTP client.
- [x] CLI status check and API-format workflow submission.
- [x] Workflow history polling and output image retrieval.
- [x] Loopback-only URL policy.
- [x] Unit tests and Windows CI for Python 3.11 and 3.12.
- [ ] Live ComfyUI integration verified on Windows 11.
- [ ] End-to-end generation verified on RX 6650 XT.

## 4. Desktop foundation — PR #10

- [x] Tauri 2 host and React 18 / TypeScript / Vite / Tailwind CSS frontend.
- [x] Dashboard with real ComfyUI status check through the existing CLI.
- [x] Loopback URL validation in frontend and native command.
- [x] Explicit unavailable states for functions not connected.
- [x] Vite and Vitest configuration split to avoid duplicate Vite type identities.
- [ ] Windows CI Tauri compilation.
- [ ] Native Windows 11 launch and clean-machine validation.

### Current CI finding

The latest observed Desktop foundation workflow run (49302754317) passed frontend unit tests and the TypeScript/Vite production build, but failed in the Tauri backend build because `src-tauri/icons/icon.ico` is missing. This is a concrete build blocker; do not mark the desktop build as passing until the native resource is supplied and the workflow rerun succeeds. Agent 5 owns the PR #10 native build fix. The workspace-pages branch intentionally does not modify `src-tauri/`.

## 5. Desktop workspace pages — feat/desktop-workspace-pages

This branch is stacked on PR #10 to keep the UI work separate from Agent 5's native build fix.

- [x] Add real navigation between overview, generation, models, gallery, history, and settings views.
- [x] Add an editable generation form for positive/negative prompts, width, height, steps, CFG scale, and optional seed.
- [x] Validate required prompt, dimensions (64–2048 and multiple of 8), steps, CFG, and seed in a tested pure helper.
- [x] Save generation form settings locally and restore them on next app load.
- [x] Add reset action and visible validation feedback.
- [x] Add settings view with loopback-only ComfyUI address testing and local preference storage.
- [x] Add explicit empty states for model manager, gallery, and history.
- [ ] Connect generation settings to a reviewed ComfyUI API workflow template and submit through a safe native command.
- [ ] Connect generated outputs and metadata to persistent gallery/history storage.
- [ ] Connect model discovery/import to actual ComfyUI model folders.
- [ ] Connect runtime and hardware telemetry when the owning backend supplies real data.

Important limitation: the generation form currently edits, validates, and locally saves parameters only. It does not submit workflows or start inference. Models, gallery, and history are honest placeholders, not simulated data.

### PR #11 TypeScript correction

- [x] Remove unused `ArrowDownToLine`, `ArrowLeft`, and `FolderOpen` imports from `src/App.tsx`.
- [x] Preserve the existing navigation, local settings, validation, and explicit unavailable states.
- [x] Windows CI run 49326575634, attempt 2: frontend unit tests passed; TypeScript check and Vite production build passed.
- [ ] Complete the inherited Windows Tauri compile check; attempt 2 is currently running against the updated PR #10 base.

The initial PR #11 run passed all 13 frontend unit tests and failed only at TypeScript checking with TS6133 for the three unused imports. In the corrected run, all frontend tests and the TypeScript/Vite production build pass. The first Tauri attempt failed because it checked out the older base before Agent 5's icon commit; attempt 2 is rerunning against the updated base. The UI also prevents saving generation settings while validation errors remain.

## 6. GPU compatibility

No GPU/backend combination is validated yet. DirectML, Vulkan, ROCm/HIP, and CPU execution must not be described as supported without documented end-to-end testing.

## 7. Next recommended tasks

1. Agent 5: fix the missing Tauri Windows icon/resource and rerun PR #10 CI.
2. Desktop: add a reviewed API workflow contract and a native operation that submits only validated local workflows; do not add arbitrary process execution.
3. Runtime: verify live ComfyUI and end-to-end generation on Windows 11.
4. AMD: document actual RX 6650 XT backend capability and memory behavior.
