# Engine-ialocal

Open-source, local-first AI image generation engine for Windows 11, with AMD GPU compatibility as a key validation target.

> Early prototype: the repository currently provides a Python CLI adapter for a ComfyUI server running on the same PC. It is not yet a desktop application and does not bundle ComfyUI or model weights.

## Current capabilities

- Check a local ComfyUI server's system information.
- Report best-effort local GPU, CPU, RAM, Windows, and display-driver inventory with the hardware command.
- Submit a ComfyUI API-format workflow.
- Wait for execution history to report completion.
- Download generated image outputs to a local folder.
- Keep the runtime connection on loopback addresses only.
- Run unit tests without a GPU or a ComfyUI installation.

## Quick start

Requirements: Windows 11, Python 3.11+, and a separately installed local ComfyUI instance.

    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install -e .
    localai-engine hardware
    localai-engine --server http://127.0.0.1:8188 status

Export a workflow from ComfyUI using Save (API Format), then run:

    localai-engine generate --workflow .\workflows\first-image-api.json --output .\output

See docs/COMFYUI_SETUP.md for the full setup and troubleshooting.

The hardware report is best-effort. Dedicated VRAM can be unavailable and is deliberately not guessed from unreliable legacy Windows fields. Hardware detection does not validate an inference backend.

## Development

    python -m unittest discover -s tests -v

No runtime dependencies are required for the initial Python client.

## Hardware support

The AMD Radeon RX 6650 XT (8 GB) is the initial reference GPU, but no backend is marked as supported yet. See docs/GPU_COMPATIBILITY.md. ComfyUI connectivity or system detection does not prove successful inference.

## Project documentation

- AGENTS.md
- docs/PROJECT_STATUS.md
- docs/ROADMAP.md
- docs/ARCHITECTURE.md
- docs/COMFYUI_SETUP.md
- docs/GPU_COMPATIBILITY.md
- docs/adr/0001-comfyui-runtime.md

## License

The repository license has not yet been selected.
