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
| Other supported families | `clip_vision/`, `style_models/`, `hypernetworks/`, `vae_approx/`, `gligen/`, `photomaker/`, `model_patches/`, `audio_encoders/` |

ComfyUI's standard weight-file extension set currently includes `.ckpt`, `.pt`, `.pt2`, `.bin`, `.pth`, `.safetensors`, `.pkl`, and `.sft`. The scanner uses the directory category as the primary type signal; extensions alone cannot distinguish a checkpoint from a LoRA or VAE. Folder-based Diffusers repositories and YAML config files are not indexed as individual weight files in this first increment.

References: [ComfyUI `folder_paths.py`](https://github.com/comfyanonymous/ComfyUI/blob/master/folder_paths.py) and [ComfyUI extra model paths example](https://github.com/comfyanonymous/ComfyUI/blob/master/extra_model_paths.yaml.example).

## Python API

```python
from pathlib import Path
from localai_engine.models import ModelScanner, default_model_directories

scanner = ModelScanner(default_model_directories(Path(r"D:\\AI\\ComfyUI")))
result = scanner.scan()

for model in result.models:
    print(model.category, model.name, model.size_bytes, model.readable, model.path)

for problem in result.directory_issues:
    print("Directory unavailable:", problem.category, problem.path, problem.issue)
```

Callers can pass a mapping of category names to one or more **absolute** directory paths to use custom ComfyUI layouts. Only the categories in `MODEL_CATEGORIES` are accepted.

## Indexed information and validation limits

Each `ModelEntry` contains its display name, category, resolved path, relative path, extension, file size, UTC modification timestamp, a basic read check, and an optional issue. The scanner reads at most one byte from each candidate file to detect common I/O/permission failures. It does not calculate hashes, inspect tensor metadata, verify model architecture, or load weights into memory.

Missing configured directories and directory traversal errors are returned as `directory_issues`. Empty or unreadable files remain visible with `readable=False` and a diagnostic. Unknown extensions are ignored.

## Path safety

- Relative configured paths are rejected; configuration must be explicit.
- The scanner never creates missing directories.
- Directory symlinks are not traversed.
- Files resolving outside their configured root are marked unreadable.
- The scanner performs no network requests and no writes.

## Not implemented yet

- Desktop model-manager UI or persisted path preferences.
- Parsing model metadata (architecture, base model, tensor details, hashes).
- Model download/catalog integration, source verification, checksums, and explicit download confirmation.
- Model installation, deletion, relocation, or automatic runtime activation.

Any future downloader must be a separate explicit user action with trusted-source allow-listing, checksum verification where available, safe temporary-file handling, and clear destination confirmation.
