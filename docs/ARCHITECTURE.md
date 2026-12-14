# Architecture

## Current implementation

### Python runtime

- `src/localai_engine/comfyui.py`: dependency-free HTTP adapter for local ComfyUI.
- `src/localai_engine/cli.py`: CLI for runtime status and API-format workflow execution.
- `tests/`: Python unit tests for URL policy, workflow submission, history handling, and output saving.

### Windows desktop foundation

- `src/`: React + TypeScript UI, built with Vite and Tailwind CSS.
- `src-tauri/`: Tauri 2 host and narrowly scoped native commands.
- The dashboard provides an editable ComfyUI address and a real connection check through the existing `localai-engine status` CLI.
- The native command validates loopback-only URLs and invokes the CLI without a shell. The CLI must be installed and available on the desktop process PATH.
- GPU telemetry, generation, queue, models, gallery, and history are explicitly unavailable; no metrics are fabricated.

## Intended evolution

    Windows Desktop UI (Tauri 2 + React)
                 | Tauri IPC
       Local application orchestration
                 | Python runtime CLI/API
              ComfyUI adapter
                 | Local ComfyUI + backend
                 | Models + generated images

The UI and native host are a foundation, not a complete generation workflow. A dedicated long-running Python application API may replace CLI subprocess calls when queueing, cancellation, and progress streaming are implemented.

## Boundaries

- Runtime adapters own communication with inference engines.
- The desktop host exposes an allowlist of native operations; it is not an arbitrary shell bridge.
- The application core owns settings, generation jobs, output metadata, and future persistence.
- The desktop UI must not directly manage model files or assume GPU backends.
- Model weights and generated images stay local unless an explicitly enabled feature says otherwise.

## Deferred decisions

The persistent application API, long-running process manager, database schema, multi-backend abstraction, model manager, and installer remain open. Tauri bundling is disabled until clean-machine packaging is validated.
