# Architecture

## Current implementation

The repository contains a small Python package under src/localai_engine.

- comfyui.py: dependency-free HTTP adapter for a local ComfyUI server.
- cli.py: developer CLI for checking the runtime and executing an API-format workflow.
- tests/: unit tests for URL policy, workflow submission, history handling, and output saving.

The adapter is intentionally limited to loopback network addresses. It submits a workflow to ComfyUI, polls its history endpoint, and retrieves final image artifacts through its view endpoint.

## Intended evolution

    Windows Desktop UI
             |
    Local orchestration / application API
             |
    Runtime adapter interface
             |
    ComfyUI adapter (first implementation)
             |
    Local ComfyUI process and selected backend
             |
    Model files + generated image outputs

The UI and orchestration layers are not implemented yet. Do not treat this diagram as a description of shipped features.

## Boundaries

- Runtime adapters own communication with their respective inference engines.
- The application core owns settings, generation jobs, output metadata, and future persistence.
- The desktop UI must not directly manage model files or make assumptions about GPU backends.
- Model weights and generated images stay on the user's machine unless a future explicitly enabled feature says otherwise.

## Deferred decisions

The final desktop framework, long-running process manager, database schema, multi-backend abstraction, and installer remain open until the first local generation proof of concept is validated.
