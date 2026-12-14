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

Do not expose the ComfyUI server to your LAN or the public internet for this prototype. LocalAI Engine deliberately accepts loopback addresses only.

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

The command submits the workflow, waits for completion, and downloads image outputs into output. Use a valid API-format workflow that references a model installed in ComfyUI.

You can increase the wait limit with --timeout 1800.

## Interrupt a generation

Press Ctrl+C while the CLI is waiting for a generation. The CLI sends ComfyUI's POST /interrupt request and exits with status code 130.

Important: ComfyUI's /interrupt endpoint stops the currently executing prompt globally; it is not scoped to the prompt ID submitted by LocalAI Engine. With multiple concurrent generations, this may stop a different prompt than the one whose CLI received Ctrl+C. Do not use this prototype's interrupt action when other clients or independent generations are sharing the same ComfyUI server.

## Reliability behavior

- Runtime requests have a finite, positive timeout. During history polling, each request's socket timeout is capped by the remaining generation wait budget. This is not a strict wall-clock guarantee if a server slowly trickles response data.
- Prompt IDs are validated before they are inserted into history URLs.
- Concurrent calls to `generate()` on one client instance are supported: each tracks its own ComfyUI prompt ID and saves files under that ID. ComfyUI controls actual scheduling and VRAM contention; LocalAI Engine does not yet provide a bounded queue or concurrency limit.
- Transport failures and HTTP errors are surfaced without automatic retries. In particular, workflow submission is not retried after a timeout because the server may have accepted the prompt even if the response was lost.
- Image downloads are written to a temporary file in the destination directory and atomically moved into place, so interrupted writes do not leave partial final images.
- Connection, HTTP, invalid JSON, and workflow errors are surfaced as actionable CLI messages.

## Troubleshooting

- Connection refused: start ComfyUI and confirm the local address and port.
- Workflow rejected: re-export using API format and check that custom nodes and model names exist.
- No image outputs: ensure the workflow includes an output node such as SaveImage.
- Out of memory or backend errors: these originate in the selected ComfyUI backend/model configuration. This prototype does not silently claim a CPU fallback.

## Hardware validation

The RX 6650 XT has not yet been validated by this repository's maintainers with a complete ComfyUI generation run. Record the exact Windows build, GPU driver, ComfyUI version, backend, model, image dimensions, settings, and result before marking any backend as supported.
