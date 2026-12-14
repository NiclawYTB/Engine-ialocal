# Architecture

## Current implementation

### Python runtime

- `src/localai_engine/comfyui.py`: dependency-free HTTP adapter for local ComfyUI.
- `src/localai_engine/cli.py`: CLI for runtime status and API-format workflow execution.
- `tests/`: Python unit tests for URL policy, workflow submission, history handling, and output saving.

### Windows desktop

- `src/`: React 18 + TypeScript UI, built with Vite and Tailwind CSS.
- `src-tauri/`: Tauri 2 host and allowlisted native commands.
- The overview provides a real ComfyUI status check through the existing `localai-engine status` CLI.
- The native command validates loopback-only URLs and invokes the CLI without a shell.
- The generation view currently edits and validates prompt, negative prompt, dimensions, steps, CFG, and seed. These settings can be saved locally; they are not yet translated into a ComfyUI workflow or submitted.
- Models, gallery, and history pages are explicit empty states. They do not enumerate files or invent generation records.
- Settings store the ComfyUI loopback address after a successful status check and store UI preferences locally.
- GPU telemetry remains unavailable until a real backend source is integrated.

## Intended evolution

    Windows Desktop UI (Tauri 2 + React)
                 | Tauri IPC (allowlisted operations)
       Local application orchestration
                 | Python runtime API / CLI
              ComfyUI adapter
                 | Local ComfyUI + validated backend
                 | Models + generated images + metadata

The current desktop is a UI foundation. A dedicated application API or narrowly scoped native workflow command is required before the generation form can execute inference. The desktop must not become an arbitrary shell bridge or reimplement ComfyUI.

## Boundaries

- Runtime adapters own communication with inference engines.
- The desktop host exposes an allowlist of native operations; never arbitrary process execution.
- The application core owns settings, generation jobs, output metadata, and future persistence.
- The UI must not directly manage model files or assume GPU backends.
- Model weights, prompts, and generated images stay local unless an explicitly enabled feature says otherwise.

## Deferred decisions

The workflow-to-ComfyUI mapping, persistent application API, long-running process manager, database schema, model manager, monitoring source, and Windows installer remain open. Tauri bundling remains disabled until clean-machine packaging is validated.
