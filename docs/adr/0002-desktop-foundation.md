# ADR 0002: Tauri 2 + React desktop foundation

- Status: Accepted for the first desktop foundation.
- Date: 2026-12-14

## Context

The repository already has a dependency-free Python CLI and ComfyUI adapter, but no application HTTP API. The first desktop increment must avoid changing the runtime package or creating a second inference implementation.

## Decision

- Use Tauri 2 for the Windows desktop host.
- Use React 18, TypeScript, Vite, and Tailwind CSS 4 for the interface.
- Keep the desktop host in `src-tauri/` and the UI in `src/`.
- Use Tauri IPC for native operations. The initial `check_runtime` command validates a loopback-only URL and invokes the existing `localai-engine status` CLI without a shell.
- Do not expose arbitrary process execution, remote hosts, workflow submission, or model-file operations to the frontend.
- Keep bundling disabled until clean-machine packaging and runtime discovery are validated.

## Consequences

- The desktop can verify the existing ComfyUI runtime without reimplementing its HTTP adapter.
- The CLI must be installed and discoverable in the Windows process PATH.
- Generation, queue, model management, history, and hardware telemetry remain unimplemented.
- The open redirect-hardening PR must be reviewed before workflow submission is exposed through the desktop.
- Tauri and frontend dependencies are isolated from Python runtime and GPU modules.

## Validation

Frontend unit tests and production build are checked in GitHub Actions. Rust unit tests cover loopback URL validation; Windows CI compiles the Tauri backend. A live Windows launch and ComfyUI connection still require maintainer-machine validation.
