# Engine-ialocal

**Engine-ialocal** is an open-source, local-first AI image-generation project focused on Windows 11. Its goal is to make image generation accessible directly on a user's own PC, without requiring a cloud image-generation service or paying for each generation.

The long-term ambition is an approachable desktop experience whose workflow feels as simple as ChatGPT Images: describe an image, configure a few options, generate it, and find the result in a local gallery. The project is still at an early stage, and that experience is a goal—not a claim about the current feature set.

> **Current state:** the main branch contains a Python command-line client that can communicate with a ComfyUI server running locally, submit an API-format workflow, wait for its result, and save returned images. The desktop application, bundled runtime, model manager, and validated GPU inference are not yet part of the main release.

## Project at a glance

- **Platform:** Windows 11
- **Initial runtime integration:** [ComfyUI](https://github.com/comfyanonymous/ComfyUI)
- **Primary hardware validation target:** AMD Radeon RX 6650 XT (8 GB VRAM)
- **Current application layer:** Python CLI prototype
- **Privacy principle:** local execution by default; no silent upload of prompts, images, models, or telemetry
- **License:** not selected yet

## Feature status

The labels below describe the repository's actual state. Work in an open pull request is not considered shipped until it is merged.

### Implemented on `main`

- Python package and `localai-engine` CLI entry point (Python 3.11+).
- Check the system information reported by a local ComfyUI server.
- Submit a ComfyUI workflow exported in **API format**.
- Poll the workflow history until completion or failure.
- Retrieve generated image outputs and save them to a local folder.
- Restrict ComfyUI connections to loopback addresses on the same PC.
- Refuse HTTP redirects to prevent a local runtime from forwarding workflow data elsewhere.
- Validate prompt IDs, finite timeouts, JSON/history/image responses, and save downloaded images atomically.
- Send an explicit ComfyUI interrupt on CLI Ctrl+C (ComfyUI interruption is global, not prompt-specific).
- Keep concurrent generation requests isolated and bound history-request timeouts to the remaining wait budget.
- Automated unit tests and Windows CI for the Python runtime baseline.

These capabilities prove that the client/runtime integration is implemented; they do **not** prove that a particular GPU/backend can load a model or generate an image successfully.

### In progress — open pull requests

The following work is proposed in open PRs and is not yet included in `main`:

- Windows desktop foundation and generation workspace pages.
- Windows hardware inventory and conservative GPU/backend capability reporting.
- Read-only discovery of locally installed ComfyUI models.

See the [open pull requests](https://github.com/NiclawYTB/Engine-ialocal/pulls) for the exact scope, dependencies, and CI status of each proposal.

### Planned

- A complete, reliable end-to-end generation journey from the desktop interface.
- GPU/backend capability detection with clear distinctions between detected, available, experimental, and validated.
- Better VRAM awareness, memory-safe settings, and graceful out-of-memory handling.
- Model management: discovery, import workflow, metadata, and storage locations.
- Automatic preparation or selection of compatible ComfyUI workflows.
- Managed ComfyUI startup, shutdown, and connection lifecycle.
- Generation queue, progress reporting, and safe cancellation.
- Local gallery, generation history, and reproducible settings.
- GPU, CPU, RAM, and VRAM monitoring.
- Windows packaging as a reproducible executable/installer.

The roadmap is intentionally incremental: reliable local generation and hardware validation come before advanced UI polish or optional AI features.

## The intended image-generation experience

We want to progressively approach the usability and output quality people expect from modern image-generation products, including:

- Natural-language prompts that are easy to write and refine.
- Detailed, coherent, aesthetically pleasing images.
- Photorealistic styles when the selected model supports them.
- Higher output resolutions and useful generation controls.
- Clear access to parameters such as dimensions, steps, seed, and model.

**This quality level has not been achieved or validated by the project yet.** Results will depend on the chosen model, workflow, available VRAM, GPU/backend compatibility, and performance work. A local application cannot make a model exceed the capabilities of its weights or the computer running it.

## Hardware and GPU compatibility

The AMD Radeon RX 6650 XT with 8 GB of VRAM is the first reference target. It is a validation target, **not a currently supported or certified configuration**.

No GPU/backend combination is currently validated by the maintainers for complete image inference. In particular, DirectML, Vulkan, ROCm/HIP, and CPU execution must not be assumed to work just because a package can be installed or a device can be detected.

We intend to:

- Measure model loading, inference time, and peak VRAM use on real hardware.
- Investigate suitable Windows backends independently.
- Report backend availability separately from successful inference validation.
- Handle memory pressure and unsupported configurations with explicit errors rather than misleading fallbacks.

See the [GPU compatibility matrix](docs/GPU_COMPATIBILITY.md) for the current validation record.

## Long-term research: Engine Battery System

<sub>Status: Research — not implemented.</sub>

The **Engine Battery System** is a long-term research idea for making future generations feel more responsive by using suitable periods of PC inactivity to prepare reusable resources.

Possible areas to investigate include:

- Intelligent preloading of models that are likely to be used.
- Caching reusable resources and intermediate data where technically valid.
- Preparing selected non-user-specific operations ahead of a request.
- Smarter allocation of GPU memory and system RAM.
- Background task scheduling that yields to foreground applications.
- An internal **battery or credit indicator** representing prepared resources or available preparation capacity.

The intended benefit is to reduce avoidable setup and waiting time when a user starts a generation. The system would need carefully designed measurements to establish whether it actually improves end-to-end latency.

### Important technical limits

- It cannot create free computing power or make hardware perform work it is physically unable to do.
- Its internal battery/credits would **not** be real API tokens and would not represent a supply of external model tokens.
- Preloading and caching consume real time, electricity, RAM, VRAM, and storage; gains must be measured against those costs.
- It must respect temperature, power, memory, and system-load limits, and stop or yield when resources are needed by the user.
- Users must be able to inspect, control, pause, and disable background work.
- Prompts, images, model files, and personal data must not be sent to a remote service without explicit, informed consent.

This is an ambitious research direction, not a feature, performance guarantee, or release commitment.

## Quick start — current CLI prototype

### Requirements

- Windows 11
- Python 3.11 or newer
- A separately installed ComfyUI instance running on the same PC
- A model installed in ComfyUI
- A workflow exported from ComfyUI using **Save (API Format)**

Engine-ialocal does not currently install ComfyUI, download model weights, install GPU drivers, or bundle a model.

### Install the project

Run these commands from PowerShell in the repository directory:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

### Check the local ComfyUI connection

```powershell
localai-engine --server http://127.0.0.1:8188 status
```

This reports the information returned by ComfyUI. It is not a GPU inference test.

### Run an API-format workflow

```powershell
localai-engine --server http://127.0.0.1:8188 generate --workflow .\workflows\first-image-api.json --output .\output
```

The workflow file must exist and reference models/nodes available in your ComfyUI installation. Generated outputs are saved in the selected local output directory.

For setup details and troubleshooting, read [the ComfyUI setup guide](docs/COMFYUI_SETUP.md).

## Development and tests

The initial Python client has no third-party runtime dependencies.

```powershell
python -m unittest discover -s tests -v
```

The repository also uses Windows CI to test the Python runtime on supported Python versions. See the Actions checks and individual pull requests for current results.

## Contributing

Contributions are welcome—especially focused improvements to runtime reliability, Windows compatibility, GPU validation, memory management, tests, and documentation.

Before opening a pull request:

1. Read [AGENTS.md](AGENTS.md) and the current [project status](docs/PROJECT_STATUS.md).
2. Check the [roadmap](docs/ROADMAP.md), open PRs, and existing implementation to avoid duplicated work.
3. Keep changes scoped and add tests for behavior changes.
4. Report exactly what you tested. Do not claim GPU/backend support without a successful, reproducible inference test on the stated hardware.
5. Preserve the local-first privacy model.

Useful project documents:

- [Project status](docs/PROJECT_STATUS.md) — current implementation and validation facts.
- [Roadmap](docs/ROADMAP.md) — milestones and acceptance criteria.
- [Architecture](docs/ARCHITECTURE.md) — current code boundaries and intended evolution.
- [ComfyUI setup](docs/COMFYUI_SETUP.md) — local runtime installation and usage.
- [GPU compatibility](docs/GPU_COMPATIBILITY.md) — hardware/backend validation matrix.
- [Contributor instructions](AGENTS.md) — repository workflow and engineering rules.

## Project principles

- **Open source:** build in public and make contributions reviewable.
- **Local-first:** keep inference and user data on the user's own machine by default.
- **Privacy:** never silently transfer prompts, images, model files, or telemetry.
- **Hardware transparency:** distinguish detection from real compatibility.
- **Measured performance:** publish reproducible measurements instead of speculative claims.
- **Community-driven:** welcome contributions while keeping the codebase maintainable.

## License

The project license has not yet been selected. Until a license is added, do not assume that the repository is available for unrestricted reuse or redistribution.
