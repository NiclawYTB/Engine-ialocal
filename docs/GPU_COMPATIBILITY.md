# GPU compatibility and backend evaluation

No GPU/backend combination is validated by this repository. Hardware enumeration, driver presence, a runtime package import, and successful inference are four different levels of evidence.

## Reference hardware inventory

The target machine is Windows 11 64-bit with an AMD Radeon RX 6650 XT (RDNA2, 8 GB dedicated VRAM). The detector can identify the display adapter, vendor ID, driver version, CPU, logical/physical core counts, Windows build, and system RAM when Windows CIM provides them.

Dedicated VRAM is currently reported as unavailable. The legacy Win32_VideoController.AdapterRAM field is not reliable for modern GPUs because it can be truncated; the detector intentionally does not display that value as a capacity. The 8 GB figure above is the reference hardware specification, not a value measured by this program.

## Backend comparison for Windows 11 + RX 6650 XT

| Backend | Windows path | RX 6650 XT evidence | Current project position |
|---|---|---|---|
| DirectML | DirectX 12 machine-learning API; broad DX12 GPU coverage | The GPU is a modern AMD DX12-class adapter, but that alone does not prove the ComfyUI/PyTorch stack works | Candidate for a controlled experiment, not validated. Microsoft says DirectML is in maintenance mode and recommends considering Windows ML on Windows 11 24H2+ |
| Vulkan | Vulkan compute through a framework/runtime that explicitly implements it | No tested end-to-end ComfyUI inference path for this exact card and stack is recorded here | Research only; do not treat Vulkan driver availability as a ComfyUI backend |
| ROCm / HIP | AMD GPU compute stack with version-specific Windows support | AMD's current ROCm 7.2.1 PyTorch-on-Windows GPU table does not list RX 6650 XT. An older HIP SDK system-requirements table lists RX 6650 XT as runtime-supported but HIP SDK-unsupported. Support is therefore version/component-specific | Not validated; do not claim support or install arbitrary Linux ROCm packages on Windows |
| CPU | Framework-specific CPU inference | Generally available where the selected framework provides CPU kernels; no generation benchmark has been run here | Safe compatibility fallback candidate, but it must be explicit and performance is unknown |

Sources:
- Microsoft DirectML overview: https://learn.microsoft.com/en-us/windows/ai/directml
- DirectML maintenance-mode notice: https://github.com/microsoft/DirectML
- AMD ROCm Windows compatibility matrix: https://rocm.docs.amd.com/projects/radeon-ryzen/en/latest/docs/compatibility/compatibilityrad/windows/windows_compatibility.html
- AMD HIP SDK Windows system requirements (versioned documentation): https://rocm.docs.amd.com/projects/radeon-ryzen/en/docs-7.1.1/docs/shared/hipsdk/reference/system-requirements.html

## Recommended architecture

1. Keep hardware inventory independent from inference backends. It reports devices and resource information only.
2. Model backend states separately: not detected, dependency missing, detected/initializable, experimental, and validated. Never infer one state from another.
3. Let the selected runtime (initially ComfyUI) report the backend it actually started with. The application must not guess it from the GPU vendor.
4. Evaluate DirectML only with a pinned ComfyUI/PyTorch integration and an actual image workflow. Compare against CPU on the same model and settings.
5. Revisit ROCm/HIP only against the exact AMD version matrix and package set for Windows. Treat Vulkan as a separate integration project, not a generic switch.

## Memory and out-of-memory policy

- Keep dedicated VRAM capacity, current dedicated-memory usage, shared GPU memory, and system RAM as distinct fields.
- Never substitute total system RAM for VRAM or infer a card's capacity from its marketing name.
- No reliable dedicated-VRAM capacity source is implemented yet; show it as unavailable.
- The initial 8 GB reference capacity is a planning constraint, not a live measurement.
- A future estimator must account for model weights, precision, activations, resolution, batch size, VAE, and runtime overhead. Do not promise that a model fits based only on checkpoint size.
- Preserve the original backend error and tell the user which setting/runtime failed. Do not silently retry on CPU.
- Future recovery may offer an explicit lower-memory retry (for example, reduced resolution or batch size) only after the user confirms; it must not overwrite the original generation settings.

## Validation matrix

| GPU / backend | Device detection | Backend initialization | Model load | Image generation | Status |
|---|---|---|---|---|---|
| RX 6650 XT / DirectML | Not tested on maintainer Windows machine | Not tested | Not tested | Not tested | Candidate only |
| RX 6650 XT / Vulkan | Not tested | Not tested | Not tested | Not tested | Unknown |
| RX 6650 XT / ROCm/HIP on Windows | Version-specific documentation reviewed; local runtime not tested | Not tested | Not tested | Not tested | Unverified |
| RX 6650 XT / CPU | Not tested | Not tested | Not tested | Not tested | Unverified |

## Required validation record

For each real test, record:
- Windows edition and build
- GPU model, device ID, and measured dedicated VRAM
- GPU driver version
- ComfyUI version or commit
- Backend and exact runtime packages
- Model name, format, and file size
- Resolution, steps, sampler, batch size, and other relevant settings
- Startup result, model-load result, generation result, elapsed time
- Peak dedicated and shared GPU memory if measured
- Output correctness, errors, and repeat-run behavior

Only mark a row validated after a complete, repeatable image generation on the exact hardware and software stack.
