# Engine-ialocal

Open-source, local-first AI image generation engine for Windows 11, with AMD GPU compatibility as a key validation target.

> Early prototype: the repository contains a Python CLI adapter for a separately installed local ComfyUI server and an initial Tauri desktop foundation. It does not bundle ComfyUI or model weights.

## Current capabilities

- Check a local ComfyUI server's system information from the Python CLI.
- Submit a ComfyUI API-format workflow through the CLI, poll history, and download image outputs.
- Launch a Tauri 2 + React desktop dashboard.
- Test the local ComfyUI connection from the desktop through the existing CLI.
- Restrict configured runtime URLs to loopback addresses.
- Run Python and frontend unit tests without a GPU.

The desktop does not yet submit image generations. Model management, queue, gallery, history, and hardware monitoring are not implemented.

## Runtime quick start

Requirements: Windows 11, Python 3.11+, and a separately installed local ComfyUI instance.

    py -3.11 -m venv .venv
    .\\.venv\\Scripts\\Activate.ps1
    python -m pip install -e .
    localai-engine --server http://127.0.0.1:8188 status

Export a workflow from ComfyUI using Save (API Format), then run:

    localai-engine generate --workflow .\\workflows\\first-image-api.json --output .\\output

See [docs/COMFYUI_SETUP.md](docs/COMFYUI_SETUP.md).

## Desktop development

Requirements: Node.js 22+, Rust stable/MSVC toolchain, and Windows WebView2 runtime.

    npm install
    npm run tauri dev

The desktop connection check calls the installed `localai-engine` executable. Install the Python package in the same environment visible to the desktop process and ensure its Scripts directory is in PATH. Frontend checks: `npm test` and `npm run check`.

Tauri bundling is disabled; no Windows installer is provided yet.

## Hardware support

The AMD Radeon RX 6650 XT (8 GB) is the initial reference GPU, but no backend is marked supported. See [docs/GPU_COMPATIBILITY.md](docs/GPU_COMPATIBILITY.md). ComfyUI connectivity does not prove successful inference.

## Documentation

- [AGENTS.md](AGENTS.md)
- [Project status](docs/PROJECT_STATUS.md)
- [Roadmap](docs/ROADMAP.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Desktop ADR](docs/adr/0002-desktop-foundation.md)
- [ComfyUI setup](docs/COMFYUI_SETUP.md)
- [GPU compatibility](docs/GPU_COMPATIBILITY.md)

## License

The repository license has not yet been selected.
