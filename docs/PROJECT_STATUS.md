# Project Status

> Last updated: 2026-12-14  
> Status: Python runtime and read-only ComfyUI model discovery implemented on feature branches; open PRs remain unmerged; live ComfyUI and GPU validation pending.

## 1. Repository snapshot

- Repository: NiclawYTB/Engine-ialocal
- Visibility: Public
- Default branch: main
- Permanent contributor instructions: AGENTS.md
- Project continuity and milestone plan: this file and docs/ROADMAP.md

The initial runtime implementation was merged into main. As of 2026-12-14, PRs #6, #8, #9, #10, #11, #12, and #13 are open and unmerged. Model discovery is developed separately on feat/model-manager-discovery (PR #12).

## 2. Product target

Build an open-source, local-first Windows 11 desktop application for AI image generation. The initial reference GPU is AMD Radeon RX 6650 XT with 8 GB VRAM.

The first user journey is intentionally narrow: start a local ComfyUI server, export a workflow in API format, submit it from LocalAI Engine, wait for completion, and save the generated image locally.

## 3. Implemented on main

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
- [ ] Desktop model-manager UI and persisted model-directory settings (Agent 3 / PRs #10–#11).
- [ ] Deep model metadata/integrity inspection and safe, explicitly confirmed installation workflows.
- [ ] Persistent generation queue, history, and settings.
- [ ] Benchmarking and performance monitoring.
- [ ] Windows installer / packaged release.
- [ ] Repository license selection.

## 5. Model discovery implementation on feat/model-manager-discovery (PR #12)

- Added a read-only Python scanner for ComfyUI model categories, including checkpoints, LoRA, VAE, ControlNet/T2I adapters, embeddings, text encoders, diffusion models, and additional model families.
- Uses ComfyUI's conventional model directories and legacy aliases (`clip`, `unet`, `t2i_adapter`).
- Indexes filename, category, extension, size, UTC modification time, resolved path, and a basic read check; it does not deserialize or load weights.
- Reports missing/unreadable directories and empty/unreadable files; does not create directories, download, or execute models.
- Expanded scanner tests cover 250-file folders, malformed-but-readable weights, unreadable files, outside-root file symlinks, Diffusers bundles, JSON serialization, bounded ComfyUI discovery, and Windows drive paths.
- GitHub Actions run 49326752300 passed all 22 repository tests on Windows with Python 3.11 and 3.12 (code/test commit 8c909260de74b5b816e511fd6276f0b52fad502f).
- This is a core discovery library, not yet a desktop model manager; no model download feature is implemented.

- ComfyUI installation discovery uses source/layout markers and bounded search roots; it does not execute ComfyUI or scan entire drives.
- Desktop consumers receive a JSON-friendly, read-only snapshot through `ModelScanResult.to_dict()`.

## 6. Architecture decisions

- Python core with a small ComfyUI adapter for the first runtime proof of concept.
- Python standard library only for the initial client; no extra HTTP dependency.
- ComfyUI API-format workflow JSON is the initial generation contract.
- The adapter only accepts loopback server URLs.
- Desktop framework, database, process manager, and additional backend adapters remain deferred.

See docs/ARCHITECTURE.md and docs/adr/0001-comfyui-runtime.md.

## 7. GPU compatibility

No GPU/backend combination is validated yet. RX 6650 XT / DirectML, Vulkan, ROCm/HIP, and CPU inference must not be described as supported until tested. See docs/GPU_COMPATIBILITY.md for the required evidence.

## 8. Validation performed

- Repository instructions, status, roadmap, README, source tree, branches, commits, pull requests, and issues were inspected before implementation.
- GitHub Actions run 49295222776 completed successfully on Windows for Python 3.11 and Python 3.12; package installation and all unit tests passed in both jobs.
- No live ComfyUI server was available for integration testing.
- No RX 6650 XT generation or performance test has been performed.

## 9. Next recommended task

Complete Desktop integration of the read-only model inventory with Agent 3 using `discover_comfyui_installations()`, `scan_comfyui_models()`, and `ModelScanResult.to_dict()`. Keep user-configured external model paths explicit and preserve the no-download/no-delete boundary.
