# ADR 0001: Keep the first image runtime behind a local ComfyUI adapter

- Status: Accepted for the first proof of concept; subject to hardware validation.
- Date: 2026-12-14

## Context

The repository starts from documentation only. Reimplementing diffusion pipelines, schedulers, model loading, and GPU kernels before proving a working generation path would create a large and risky first milestone.

ComfyUI exposes a local HTTP interface for submitting API-format workflows, checking execution history, and retrieving generated image files. This is enough to prove the first integration without coupling the core to a particular GPU runtime.

## Decision

- Implement a small Python core adapter that communicates with ComfyUI on the same PC.
- Use ComfyUI API-format workflow JSON as the initial generation contract.
- Keep the client dependency-free using Python's standard library.
- Restrict connections to loopback addresses (localhost, 127.0.0.1, ::1).
- Keep the desktop UI, queue persistence, model manager, and backend selection out of this first change.
- Treat ComfyUI system information as reported runtime data, not proof of RX 6650 XT compatibility.

## Consequences

- A narrow, testable integration can be delivered before choosing the final desktop stack.
- ComfyUI owns model loading and inference while LocalAI Engine owns the future user experience and orchestration.
- Users must install and start ComfyUI separately in this prototype.
- The first version accepts API-format workflow JSON rather than exposing a polished prompt form.
- Real GPU/backend support remains unknown until tested on the target hardware.

## Validation required before claiming support

Complete a generation with a documented GPU, driver, runtime version, model, image size, settings, and output. Also test missing runtime, invalid workflow, timeout, and out-of-memory behavior.
