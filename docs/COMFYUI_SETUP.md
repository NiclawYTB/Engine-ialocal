# ComfyUI local runtime prototype

This is the first runtime integration for LocalAI Engine. It talks to a ComfyUI server running on the same Windows PC.

## Requirements

- Windows 11
- Python 3.11 or newer
- A local ComfyUI installation and a model compatible with that installation
- A workflow exported in ComfyUI API format

LocalAI Engine does not download model weights or install GPU drivers in this prototype. Keep model files in ComfyUI's own model directories.

## Start ComfyUI

Start ComfyUI using the launch method appropriate for your installation. Its default local address is usually http://127.0.0.1:8188.

Do not expose the ComfyUI server to your LAN or the public internet for this prototype. LocalAI Engine deliberately accepts loopback addresses only and refuses HTTP redirects, including redirects to another local service. This prevents a local server from forwarding prompts or workflow data to a different host.

## Export an API workflow

In the ComfyUI interface, enable developer options if needed, then use Save (API Format) to export the workflow JSON. This differs from the regular workflow JSON export.

Place the exported file somewhere outside the model folders, for example workflows/first-image-api.json.

## Install in development mode

From the repository root in PowerShell:

    py -3.11 -m venv .venv
    .\.venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    python -m pip install -e .

No Python runtime dependencies are required for the first client.

## Check the connection

    localai-engine --server http://127.0.0.1:8188 status

The command prints the system information returned by ComfyUI. It does not certify that image generation works on a particular GPU.

## Generate an image

    localai-engine --server http://127.0.0.1:8188 generate --workflow .\workflows\first-image-api.json --output .\output

The command submits the workflow, waits for completion, and downloads image outputs into output. Any HTTP redirect is rejected; configure the direct ComfyUI loopback address instead. Use a valid API-format workflow that references a model installed in ComfyUI.

You can increase the wait limit with --timeout 1800.

## Interrupt a generation

Press Ctrl+C while the CLI is waiting for a generation. The CLI sends ComfyUI's POST /interrupt request and exits with status code 130.

Important: ComfyUI's /interrupt endpoint stops the currently executing prompt globally; it is not scoped to the prompt ID submitted by LocalAI Engine. Do not use this prototype's interrupt action when other clients are sharing the same ComfyUI server.

## Reliability behavior

- Runtime requests have a finite, positive timeout.
- Prompt IDs are validated before they are inserted into history URLs.
- Image downloads are written to a temporary file in the destination directory and atomically moved into place, so interrupted writes do not leave partial final images.
- Connection, HTTP, invalid JSON, and workflow errors are surfaced as actionable CLI messages.

## Troubleshooting

- Connection refused: start ComfyUI and confirm the local address and port.
- HTTP redirect refused: use the direct ComfyUI loopback URL and remove any redirecting proxy.
- Workflow rejected: re-export using API format and check that custom nodes and model names exist.
- No image outputs: ensure the workflow includes an output node such as SaveImage.
- Out of memory or backend errors: these originate in the selected ComfyUI backend/model configuration. This prototype does not silently claim a CPU fallback.

## Hardware validation

The RX 6650 XT has not yet been validated by this repository's maintainers with a complete ComfyUI generation run. Record the exact Windows build, GPU driver, ComfyUI version, backend, model, image dimensions, settings, and result before marking any backend as supported.

## Concurrent generation behavior

Calls to generate() on one client keep their prompt IDs and output filenames isolated. ComfyUI remains responsible for scheduling and VRAM contention; LocalAI Engine does not yet provide a bounded or VRAM-aware queue.

History polling caps each request timeout to the remaining generation wait budget. The urllib socket timeout is an inactivity timeout, not a strict wall-clock deadline if a server slowly trickles response data.

Do not use the global /interrupt endpoint as if it cancelled one specific generation. With concurrent prompts it may interrupt a different active prompt.
