# GPU compatibility and backend evaluation

No GPU/backend combination is validated by this repository. Hardware enumeration, driver presence, a runtime package import, and successful inference are four different levels of evidence.

## Reference hardware inventory

The target machine is Windows 11 64-bit with an AMD Radeon RX 6650 XT (RDNA2, 8 GB dedicated VRAM). The detector reads the display-adapter name, PCI vendor/device IDs, Windows driver version, CPU/core counts, OS build, and total/available system RAM when Windows CIM provides them.

Dedicated VRAM capacity is queried through DXGI `IDXGIAdapter1.GetDesc1` and matched to the Windows display adapter by exact PCI vendor and device IDs. Multiple DXGI entries with the same PCI IDs are accepted only when they report one consistent positive capacity; conflicting capacities are treated as ambiguous and remain null. If DXGI is unavailable or no exact match exists, capacity remains null. The legacy `Win32_VideoController.AdapterRAM` field is ignored because it can be truncated on modern GPUs. The RX 6650 XT's 8 GB is a reference specification, not proof that the current machine returned that value. Current VRAM usage is not yet collected.

## Backend inventory semantics

The hardware report includes candidate backend observations for DirectML, Vulkan, ROCm/HIP, and CPU. The JSON fields intentionally keep these states separate:

- `detection_status`: package/loader observation only (for example `detected_unvalidated` or `not_detected`).
- `availability_status`: `prerequisites_detected` or `prerequisites_missing`; this is not proof that the backend can initialize or execute.
- `experimental`: true for unvalidated backend candidates.
- `runtime_initialized`: always false in this inventory-only probe; no backend is initialized.
- `inference_validated`: always false until a repeatable model load and image generation are completed.

These are deliberately conservative:

- `detected_unvalidated`: a relevant Python package or runtime loader was found; no device initialization or inference was attempted.
- `torch_present_hip_unconfirmed`: PyTorch exists in the inspected Python environment, but an AMD HIP runtime was not found. This is not ROCm detection.
- `package_missing`, `not_detected`, or `framework_missing`: the queried prerequisite was not found.
- `runtime_initialized` and `inference_validated` remain false for every backend. A successful ComfyUI model load and image generation are required before changing the validation state.

This checks the Python environment running LocalAI Engine. ComfyUI may use a separate virtual environment; in that case, its environment must be inspected separately. The application must prefer the backend actually reported by the running ComfyUI process over assumptions from the LocalAI Engine environment.

## Backend comparison for Windows 11 + RX 6650 XT

| Backend | Windows path | RX 6650 XT evidence | Current project position |
|---|---|---|---|
| DirectML | DirectX 12 machine-learning API; broad DX12 GPU coverage | GPU class alone does not prove the ComfyUI/PyTorch stack works | Candidate for a controlled experiment, not validated. Microsoft says DirectML is in maintenance mode and recommends considering Windows ML on Windows 11 24H2+ |
| Vulkan | Vulkan compute through a framework/runtime that explicitly implements it | No tested end-to-end ComfyUI inference path for this exact card and stack is recorded here | Research only; a loader/binding is not a ComfyUI backend |
| ROCm / HIP | AMD GPU compute stack with version-specific Windows support | AMD's current ROCm 7.2.1 PyTorch-on-Windows GPU table does not list RX 6650 XT. An older HIP SDK system-requirements table lists RX 6650 XT as runtime-supported but HIP SDK-unsupported | Not validated; do not claim support or install arbitrary Linux ROCm packages on Windows |
| CPU | Framework-specific CPU inference | No generation benchmark has been run here | Candidate fallback only; must be explicit and tested |

Sources:
- Microsoft DirectML overview: https://learn.microsoft.com/en-us/windows/ai/directml
- DirectML maintenance-mode notice: https://github.com/microsoft/DirectML
- AMD ROCm Windows compatibility matrix: https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html
- AMD HIP SDK Windows system requirements (versioned documentation): https://rocm.docs.amd.com/projects/radeon-ryzen/en/docs-7.1.1/docs/shared/hipsdk/reference/system-requirements.html
- Microsoft DXGI adapter description: https://learn.microsoft.com/en-us/windows/win32/api/dxgi1_2/nf-dxgi1_2-idxgiadapter1-getdesc1

## Recommended architecture

1. Keep hardware inventory independent from inference backends. It reports devices and resource information only.
2. Keep backend discovery, runtime initialization, experimental state, and inference validation as separate states.
3. Let the selected runtime (initially ComfyUI) report the backend it actually started with. Do not infer it from GPU vendor or package presence.
4. Evaluate DirectML only with a pinned ComfyUI/PyTorch integration and an actual image workflow. Compare against CPU on the same model and settings.
5. Revisit ROCm/HIP only against the exact AMD version matrix and package set for Windows. Treat Vulkan as a separate integration project, not a generic switch.

## Memory and out-of-memory policy

- Keep dedicated VRAM capacity, current dedicated-memory usage, shared GPU memory, and system RAM as distinct fields.
- Never substitute total system RAM for VRAM or infer a card's capacity from its marketing name.
- DXGI dedicated capacity is reported only when a PCI vendor/device match is exact; otherwise it remains unavailable with a diagnostic.
- Current dedicated/shared GPU memory usage is not implemented.
- The initial 8 GB reference capacity is a planning constraint, not a live measurement.
- A future estimator must account for model weights, precision, activations, resolution, batch size, VAE, and runtime overhead. Do not promise that a model fits based only on checkpoint size.
- Preserve the original backend error and tell the user which setting/runtime failed. Do not silently retry on CPU.
- Future recovery may offer an explicit lower-memory retry only after the user confirms; it must not overwrite the original generation settings.

## Validation matrix

| GPU / backend | Device detection | Backend initialization | Model load | Image generation | Status |
|---|---|---|---|---|---|
| RX 6650 XT / DirectML | Simulated in unit tests; real host not tested | Not tested | Not tested | Not tested | Candidate only |
| RX 6650 XT / Vulkan | Package/loader checks simulated; real host not tested | Not tested | Not tested | Not tested | Unknown |
| RX 6650 XT / ROCm/HIP on Windows | Version-specific documentation reviewed; local runtime not tested | Not tested | Not tested | Not tested | Unverified |
| RX 6650 XT / CPU | Not tested on maintainer machine | Not tested | Not tested | Not tested | Unverified |

## Required validation record

For each real test, record:
- Windows edition and build
- GPU model, PCI vendor/device ID, and DXGI dedicated VRAM capacity
- GPU driver version
- ComfyUI version or commit and its Python environment
- Backend and exact runtime packages
- Model name, format, and file size
- Resolution, steps, sampler, batch size, and other relevant settings
- Startup result, model-load result, generation result, elapsed time
- Peak dedicated and shared GPU memory if measured
- Output correctness, errors, and repeat-run behavior

Only mark a row validated after a complete, repeatable image generation on the exact hardware and software stack.
