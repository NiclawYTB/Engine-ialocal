# GPU compatibility matrix

No GPU/backend combination is currently validated by this repository. A device being listed by Windows or by a runtime does not prove that inference works.

| GPU / backend | Detection | Model load | Image generation | Status |
|---|---|---|---|---|
| AMD RX 6650 XT / DirectML | Not tested | Not tested | Not tested | Unknown |
| AMD RX 6650 XT / Vulkan | Not tested | Not tested | Not tested | Unknown |
| AMD RX 6650 XT / ROCm or HIP on Windows | Not tested | Not tested | Not tested | Unverified; do not claim support |
| AMD RX 6650 XT / CPU | Not tested | Not tested | Not tested | Not tested |

## Required validation record

For each test, record:
- Windows edition and build
- GPU model and VRAM
- GPU driver version
- ComfyUI version or commit
- Backend and exact runtime packages
- Model name, format, and file size
- Resolution, steps, sampler, batch size, and other relevant settings
- Startup result, model-load result, generation result, elapsed time
- Peak VRAM / shared GPU memory if measured
- Output correctness and any errors

Only mark a row as validated after a complete, repeatable image generation on the exact hardware and software stack.
