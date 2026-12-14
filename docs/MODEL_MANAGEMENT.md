# Local model discovery

## Scope

The Python model scanner provides a read-only inventory of model files already present on disk. It does not download, import, deserialize, execute, move, rename, or delete models. A successful filesystem read is **not** proof that a model's contents are valid or compatible with a particular ComfyUI node/backend.

## ComfyUI layout

The default directory map follows ComfyUI's `folder_paths.py` registry and retains its legacy directory aliases:

| Engine category | Default folders under `ComfyUI/models/` |
|---|---|
| Checkpoints | `checkpoints/` |
| LoRA | `loras/` |
| VAE | `vae/` |
| ControlNet / T2I adapters | `controlnet/`, `t2i_adapter/` |
| Embeddings | `embeddings/` |
| Upscalers | `upscale_models/` |
| Text encoders | `text_encoders/`, legacy `clip/` |
| Diffusion models | `diffusion_models/`, legacy `unet/` |
| Other supported families | `clip_vision/`, `style_models/`, `hypernetworks/`, `vae_approx/`, `gligen/`, `photomaker/`, `model_patches/`, `audio_encoders/`, `latent_upscale_models/`, `classifiers/`, `background_removal/`, `frame_interpolation/`, `geometry_estimation/`, `optical_flow/`, `detection/` |

ComfyUI's standard weight-file extension set currently includes `.ckpt`, `.pt`, `.pt2`, `.bin`, `.pth`, `.safetensors`, `.pkl`, and `.sft`. The scanner uses the directory category as the primary type signal; extensions alone cannot distinguish a checkpoint from a LoRA or VAE. Diffusers repositories are indexed as folders when a `model_index.json` marker is present. YAML configuration files under `models/configs` are not model weights and are intentionally excluded. ComfyUI also registers non-weight locations such as custom nodes and datasets; these are not presented as installed models.

References: [ComfyUI `folder_paths.py`](https://github.com/comfyorg/comfyui/blob/master/folder_paths.py) and [ComfyUI extra model paths example](https://github.com/comfyorg/comfyui/blob/master/extra_model_paths.yaml.example).

## Python API

```python
from pathlib import Path
from localai_engine.models import (\n    ModelScanner, default_model_directories,\n    discover_comfyui_installations, scan_comfyui_models,\n)

scanner = ModelScanner(default_model_directories(Path(r"D:\\AI\\ComfyUI")))
result = scanner.scan()

for model in result.models:
    print(model.category, model.name, model.size_bytes, model.readable, model.path)

for problem in result.directory_issues:
    print("Directory unavailable:", problem.category, problem.path, problem.issue)
```

Callers can pass a mapping of category names to one or more **absolute** directory paths to use custom ComfyUI layouts. Only the categories in `MODEL_CATEGORIES` are accepted.

## Indexed information and validation limits

Each `ModelEntry` contains its display name, category, resolved path, relative path, extension, file size, UTC modification timestamp, a basic read check, and an optional issue. The scanner reads at most one byte from each candidate file to detect common I/O/permission failures. It does not claim that corrupted or incompatible weight contents are valid. It does not calculate hashes, inspect tensor metadata, verify model architecture, or load weights into memory.

Missing configured directories and directory traversal errors are returned as `directory_issues`. Empty or unreadable files remain visible with `readable=False` and a diagnostic. Unknown extensions are ignored. Diffusers folders are recognized by `model_index.json`. The scanner does not parse tensor headers or validate model integrity: a truncated or malformed weight file may still be reported as readable if the basic filesystem read succeeds.

## ComfyUI installation discovery\n\n`discover_comfyui_installations()` checks common user folders and explicit ComfyUI-related environment paths with a bounded depth. It identifies an installation using the `main.py`, `folder_paths.py`, and `models/` markers. Pass explicit search roots to control discovery. The search does not follow symlinked directories, execute ComfyUI code, or scan entire drives implicitly.\n\nThe desktop integration boundary is read-only: call `scan_comfyui_models(root)` and serialize the immutable snapshot with `result.to_dict()`. This returns `models` and `directory_issues` arrays containing strings and primitive values suitable for a local IPC/API response.\n\n## Path safety

- Relative configured paths are rejected; configuration must be explicit.
- The scanner never creates missing directories.
- Directory symlinks are not traversed during model scanning or installation discovery.\n- File symlinks resolving outside a configured model root are reported as unreadable.
- Files resolving outside their configured root are marked unreadable.
- The scanner performs no network requests and no writes.

## Not implemented yet

- Desktop model-manager UI or persisted path preferences.
- Parsing model metadata (architecture, base model, tensor details, hashes).
- Model download/catalog integration, source verification, checksums, and explicit download confirmation.
- Model installation, deletion, relocation, or automatic runtime activation.

Any future downloader must be a separate explicit user action with trusted-source allow-listing, checksum verification where available, safe temporary-file handling, and clear destination confirmation.
