# Project Status

> Last updated: 2026-12-14
> Status: ComfyUI runtime and redirect protection are on main. Read-only ComfyUI model discovery is implemented on PR #12; Windows CI passed before the latest Diffusers marker symlink regression fix. Live ComfyUI and GPU validation remain pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Default branch: main
- Main HEAD: 78314e12876910e1f7f2a8e37731d409a476d496
- Contributor instructions: AGENTS.md
- Status and roadmap: docs/PROJECT_STATUS.md and docs/ROADMAP.md

PR #6 (redirect protection) is merged into main. PR #7 is closed and was merged into feat/comfyui-runtime-poc, not main. Open PRs: #8 runtime reliability, #9 hardware detection, #10 desktop foundation, #11 desktop workspace, #12 model discovery, and #13 runtime concurrency tests. PR #12 is kept on feat/model-manager-discovery and remains unmerged.

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The initial reference GPU is AMD Radeon RX 6650 XT with 8 GB VRAM. No backend is validated until an end-to-end inference test is documented.

## 3. Implemented on main

- [x] Python package metadata and CLI entry point.
- [x] Dependency-free ComfyUI HTTP client.
- [x] Local runtime status check, API workflow submission, history polling, and image retrieval.
- [x] Loopback-only runtime URL policy.
- [x] Refusal of HTTP redirects for all runtime requests, including POST redirect regression coverage (PR #6).
- [x] Windows CI matrix for Python 3.11 and 3.12.

These code paths are not proof of successful generation on the target GPU.

## 4. Model discovery on feat/model-manager-discovery (PR #12)

- Read-only scanner for checkpoints, LoRA, VAE, ControlNet/T2I adapters, embeddings, text encoders, diffusion models, upscalers, and complementary model families.
- ComfyUI weight extensions: .ckpt, .pt, .pt2, .bin, .pth, .safetensors, .pkl, .sft; legacy aliases clip, unet, and t2i_adapter are included.
- Diffusers directory bundles are identified by model_index.json.
- Bounded discovery of existing ComfyUI installations using main.py, folder_paths.py, and models/ markers; discovery does not execute code or scan entire drives.
- ModelScanResult.to_dict() provides a JSON-serializable read-only snapshot for Desktop IPC.
- Path checks report missing directories, empty/unreadable files, outside-root file symlinks, outside-root Diffusers marker symlinks, and traversal errors.
- No downloads, imports, deserialization, execution, moves, renames, or deletion are implemented.
- GitHub Actions run 49354948756 passed all repository tests on Windows with Python 3.11 and 3.12 on the previous PR #12 head. The external Diffusers marker symlink regression fix is now pushed and requires a fresh CI run.

A basic read check does not validate file format, model integrity, architecture, or compatibility.

## 5. Not implemented or not validated

- [ ] PR #7 history-status validation is not on main.
- [ ] Live ComfyUI connection and end-to-end image generation on Windows 11.
- [ ] GPU/backend detection and validated RX 6650 XT inference.
- [ ] Desktop model-manager UI and persisted model-directory settings (PRs #10–#11).
- [ ] Deep metadata/integrity inspection.
- [ ] Generation queue, history, monitoring, and Windows packaging.

## 6. Desktop integration contract

The desktop can consume the read-only Python API:

```python
from localai_engine.models import discover_comfyui_installations, scan_comfyui_models

installations = discover_comfyui_installations()
snapshot = scan_comfyui_models(installations[0].root)
payload = snapshot.to_dict()
```

The payload contains model records and directory issues. Desktop code owns persisted preferences and UI state; model downloads/deletion remain out of scope.

## 7. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported until tested. See docs/GPU_COMPATIBILITY.md.

## 8. Validation and next task

- Windows GitHub Actions run 49354948756 passed the pre-fix model-discovery tests on Python 3.11 and 3.12.
- A regression test now covers an external symlink used as a Diffusers model_index.json marker; CI for the new head is pending.
- No live ComfyUI server or RX 6650 XT inference test was available.
- Next: finish PR #12's security review, then validate live ComfyUI generation on a documented Windows 11 machine.
