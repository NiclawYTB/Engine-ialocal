# Project Status

> Last updated: 2026-12-14  
> Status: Python ComfyUI adapter is implemented; desktop foundation is under review; live inference and GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Desktop work: `feat/desktop-foundation` (pull request pending)
- Runtime redirect hardening: PR #6 is open and must be reviewed independently.
- Runtime history validation: PR #7 was merged into main.

## 2. Product target

Build a local-first Windows 11 desktop image-generation application. Reference GPU: AMD Radeon RX 6650 XT with 8 GB VRAM. The first desktop increment implements only the local runtime connection check.

## 3. Implemented on main

- [x] Python package and CLI.
- [x] Dependency-free ComfyUI HTTP client and local status check.
- [x] API-format workflow submission, history polling, and image retrieval through CLI.
- [x] Loopback URL validation in Python.
- [x] Unit tests, including malformed history status validation.
- [x] Windows CI for Python 3.11 and 3.12.

These code paths are not proof of successful inference on the target GPU.

## 4. Desktop foundation in feat/desktop-foundation

- [x] Tauri 2 host with minimal IPC command surface.
- [x] React + TypeScript + Vite + Tailwind CSS frontend.
- [x] Dashboard with explicit implementation states.
- [x] Editable local ComfyUI URL and connection check through existing Python CLI.
- [x] Loopback URL validation in UI and native command.
- [x] Frontend unit tests and Windows CI workflow defined.
- [ ] Windows desktop launch verified on maintainer machine.
- [ ] Live connection against installed ComfyUI verified on Windows.

No Python runtime or GPU module was changed in this desktop work.

## 5. Not implemented

- [ ] Desktop image-generation form and workflow mapping.
- [ ] Persistent queue, progress, and cancellation.
- [ ] Model manager and model storage UX.
- [ ] Gallery and generation history.
- [ ] GPU/CPU/RAM/VRAM monitoring.
- [ ] Python application API and managed runtime lifecycle.
- [ ] Windows installer / packaged release.
- [ ] RX 6650 XT backend validation.
- [ ] Repository license selection.

## 6. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported. See `docs/GPU_COMPATIBILITY.md`.

## 7. Validation

- Existing Python Windows CI run 49295222776 passed on Python 3.11 and 3.12.
- Desktop frontend tests, TypeScript build, and Rust compilation are configured in `.github/workflows/desktop.yml`; results must be taken from PR checks.
- No live ComfyUI server, Windows desktop launch, or RX 6650 XT inference test was performed in this session.

## 8. Next recommended task

After desktop CI passes, validate a Tauri launch on Windows 11 with the Python CLI installed. Then design a dedicated local application API before exposing workflow submission, queue progress, or cancellation.
