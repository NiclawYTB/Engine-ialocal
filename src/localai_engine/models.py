"""Safe, read-only discovery of local ComfyUI model files.

The scanner never downloads, imports, deserializes, or executes model files.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Mapping, Sequence

MODEL_CATEGORIES = (
    "checkpoints",
    "loras",
    "vae",
    "controlnet",
    "embeddings",
    "upscale_models",
    "text_encoders",
    "diffusion_models",
    "clip_vision",
    "style_models",
    "hypernetworks",
    "vae_approx",
    "gligen",
    "photomaker",
    "model_patches",
    "audio_encoders",
)

# Current ComfyUI supported_pt_extensions. Directory is the primary type signal.
SUPPORTED_EXTENSIONS = frozenset(
    {".ckpt", ".pt", ".pt2", ".bin", ".pth", ".safetensors", ".pkl", ".sft"}
)

# Mirrors ComfyUI's default roots, including legacy directories retained for
# existing workflows.
DEFAULT_SUBDIRECTORIES = {
    "checkpoints": ("checkpoints",),
    "loras": ("loras",),
    "vae": ("vae",),
    "controlnet": ("controlnet", "t2i_adapter"),
    "embeddings": ("embeddings",),
    "upscale_models": ("upscale_models",),
    "text_encoders": ("text_encoders", "clip"),
    "diffusion_models": ("diffusion_models", "unet"),
    "clip_vision": ("clip_vision",),
    "style_models": ("style_models",),
    "hypernetworks": ("hypernetworks",),
    "vae_approx": ("vae_approx",),
    "gligen": ("gligen",),
    "photomaker": ("photomaker",),
    "model_patches": ("model_patches",),
    "audio_encoders": ("audio_encoders",),
}


@dataclass(frozen=True)
class ModelEntry:
    """Metadata that can be obtained without loading model contents."""

    name: str
    category: str
    path: Path
    relative_path: str
    extension: str
    size_bytes: int | None
    modified_at: str | None
    readable: bool
    issue: str | None = None


@dataclass(frozen=True)
class DirectoryIssue:
    """A configured model directory that could not be scanned."""

    category: str
    path: Path
    issue: str


@dataclass(frozen=True)
class ModelScanResult:
    """Deterministic snapshot of discovered models and directory problems."""

    models: tuple[ModelEntry, ...]
    directory_issues: tuple[DirectoryIssue, ...]

    def by_category(self, category: str) -> tuple[ModelEntry, ...]:
        return tuple(model for model in self.models if model.category == category)


def default_model_directories(comfyui_root: Path | str) -> dict[str, tuple[Path, ...]]:
    """Return ComfyUI's conventional model roots, including legacy aliases."""

    root = Path(comfyui_root).expanduser()
    models_root = root / "models"
    return {
        category: tuple(models_root / subdir for subdir in subdirectories)
        for category, subdirectories in DEFAULT_SUBDIRECTORIES.items()
    }


def _normalise_directories(
    directories: Mapping[str, Path | str | Sequence[Path | str]],
) -> list[tuple[str, Path]]:
    configured: list[tuple[str, Path]] = []
    for category, values in directories.items():
        if category not in MODEL_CATEGORIES:
            raise ValueError(f"Unsupported model category: {category}")
        paths: Iterable[Path | str]
        if isinstance(values, (str, Path)):
            paths = (values,)
        else:
            paths = values
        for value in paths:
            path = Path(value).expanduser()
            if not path.is_absolute():
                raise ValueError(f"Model directory must be an absolute path: {path}")
            configured.append((category, path))
    return configured


def _inspect_file(path: Path, root: Path, category: str) -> ModelEntry:
    relative_path = path.relative_to(root).as_posix()
    try:
        resolved = path.resolve(strict=True)
        resolved_root = root.resolve(strict=True)
        if not resolved.is_relative_to(resolved_root):
            raise OSError("File resolves outside its configured model directory")
        if not resolved.is_file():
            raise OSError("Not a regular file")
        stat = resolved.stat()
        if stat.st_size <= 0:
            raise OSError("File is empty")
        # Read only one byte to detect common permission/I/O errors. Never parse weights.
        with resolved.open("rb") as handle:
            handle.read(1)
        modified = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
        return ModelEntry(
            name=path.stem,
            category=category,
            path=resolved,
            relative_path=relative_path,
            extension=path.suffix.lower(),
            size_bytes=stat.st_size,
            modified_at=modified,
            readable=True,
        )
    except (OSError, RuntimeError) as exc:
        try:
            stat = path.lstat()
            size = stat.st_size
            modified = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
        except OSError:
            size = None
            modified = None
        return ModelEntry(
            name=path.stem,
            category=category,
            path=path,
            relative_path=relative_path,
            extension=path.suffix.lower(),
            size_bytes=size,
            modified_at=modified,
            readable=False,
            issue=str(exc),
        )


class ModelScanner:
    """Index model files from explicitly configured local directories.

    Missing configured folders are reported rather than silently created.
    Symlinked directories are not traversed, and files resolving outside a
    configured root are marked unreadable. The scan is read-only.
    """

    def __init__(
        self,
        directories: Mapping[str, Path | str | Sequence[Path | str]],
        *,
        extensions: Iterable[str] = SUPPORTED_EXTENSIONS,
    ) -> None:
        self._directories = _normalise_directories(directories)
        self._extensions = frozenset(
            extension.lower() if extension.startswith(".") else f".{extension.lower()}"
            for extension in extensions
        )

    def scan(self) -> ModelScanResult:
        models: list[ModelEntry] = []
        issues: list[DirectoryIssue] = []
        seen: set[tuple[str, str]] = set()

        for category, configured_path in self._directories:
            try:
                root = configured_path.resolve(strict=True)
                if not root.is_dir():
                    raise NotADirectoryError("Configured model path is not a directory")
            except (OSError, RuntimeError) as exc:
                issues.append(DirectoryIssue(category, configured_path, str(exc)))
                continue

            def record_walk_error(error: OSError) -> None:
                issues.append(DirectoryIssue(category, Path(error.filename or root), str(error)))

            for current, dirnames, filenames in os.walk(
                root, followlinks=False, onerror=record_walk_error
            ):
                current_path = Path(current)
                safe_dirs: list[str] = []
                for dirname in sorted(dirnames):
                    candidate = current_path / dirname
                    try:
                        if candidate.is_symlink():
                            continue
                        if candidate.resolve(strict=True).is_relative_to(root):
                            safe_dirs.append(dirname)
                    except (OSError, RuntimeError):
                        continue
                dirnames[:] = safe_dirs

                for filename in sorted(filenames):
                    candidate = current_path / filename
                    if candidate.suffix.lower() not in self._extensions:
                        continue
                    identity = (category, str(candidate.absolute()).casefold())
                    if identity in seen:
                        continue
                    seen.add(identity)
                    models.append(_inspect_file(candidate, root, category))

        models.sort(key=lambda item: (item.category, item.relative_path.casefold(), item.name.casefold()))
        issues.sort(key=lambda item: (item.category, str(item.path).casefold()))
        return ModelScanResult(tuple(models), tuple(issues))
