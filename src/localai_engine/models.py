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
    "latent_upscale_models",
    "classifiers",
    "background_removal",
    "frame_interpolation",
    "geometry_estimation",
    "optical_flow",
    "detection",
    "diffusers",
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
    "latent_upscale_models": ("latent_upscale_models",),
    "classifiers": ("classifiers",),
    "background_removal": ("background_removal",),
    "frame_interpolation": ("frame_interpolation",),
    "geometry_estimation": ("geometry_estimation",),
    "optical_flow": ("optical_flow",),
    "detection": ("detection",),
    "diffusers": ("diffusers",),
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
        """Return models for one ComfyUI category."""
        return tuple(model for model in self.models if model.category == category)

    def to_dict(self) -> dict[str, list[dict[str, object]]]:
        """Return a JSON-serializable snapshot for desktop/API consumers."""
        return {
            "models": [
                {
                    "name": item.name,
                    "category": item.category,
                    "path": str(item.path),
                    "relative_path": item.relative_path,
                    "extension": item.extension,
                    "size_bytes": item.size_bytes,
                    "modified_at": item.modified_at,
                    "readable": item.readable,
                    "issue": item.issue,
                }
                for item in self.models
            ],
            "directory_issues": [
                {
                    "category": item.category,
                    "path": str(item.path),
                    "issue": item.issue,
                }
                for item in self.directory_issues
            ],
        }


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

                # Diffusers models are directory bundles, not individual weight files.
                # ComfyUI identifies these repositories by model_index.json.
                if category == "diffusers" and "model_index.json" in filenames:
                    marker = current_path / "model_index.json"
                    try:
                        # Resolve the marker itself, not just its containing directory:
                        # a marker symlink can otherwise make an external file appear
                        # to belong to an in-root Diffusers bundle.
                        resolved_marker = marker.resolve(strict=True)
                        resolved_root = root.resolve(strict=True)
                        if not resolved_marker.is_relative_to(resolved_root):
                            raise OSError(
                                "Diffusers model_index.json resolves outside its configured model directory"
                            )
                        if not resolved_marker.is_file():
                            raise OSError("Diffusers model_index.json is not a regular file")
                        marker_stat = resolved_marker.stat()
                        if marker_stat.st_size <= 0:
                            raise OSError("Diffusers model_index.json is empty")
                        with resolved_marker.open("rb") as handle:
                            handle.read(1)
                        relative = current_path.relative_to(root).as_posix()
                        identity = (category, str(current_path.absolute()).casefold())
                        if identity not in seen:
                            seen.add(identity)
                            models.append(ModelEntry(
                                name=current_path.name,
                                category=category,
                                path=current_path,
                                relative_path=relative,
                                extension="folder",
                                size_bytes=None,
                                modified_at=datetime.fromtimestamp(
                                    marker_stat.st_mtime, tz=timezone.utc
                                ).isoformat(),
                                readable=True,
                            ))
                    except (OSError, RuntimeError) as exc:
                        relative = current_path.relative_to(root).as_posix()
                        identity = (category, str(current_path.absolute()).casefold())
                        if identity not in seen:
                            seen.add(identity)
                            models.append(ModelEntry(
                                name=current_path.name,
                                category=category,
                                path=current_path,
                                relative_path=relative,
                                extension="folder",
                                size_bytes=None,
                                modified_at=None,
                                readable=False,
                                issue=str(exc),
                            ))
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


@dataclass(frozen=True)
class ComfyUIInstallation:
    """A ComfyUI checkout or portable installation found on disk."""

    root: Path
    models_dir: Path
    folder_paths_file: Path

    def to_dict(self) -> dict[str, str]:
        """Return installation paths in a JSON-friendly shape."""
        return {
            "root": str(self.root),
            "models_dir": str(self.models_dir),
            "folder_paths_file": str(self.folder_paths_file),
        }


def _is_comfyui_root(path: Path) -> bool:
    """Check stable ComfyUI source/layout markers without importing its code."""
    try:
        return (
            path.is_dir()
            and (path / "main.py").is_file()
            and (path / "folder_paths.py").is_file()
            and (path / "models").is_dir()
        )
    except OSError:
        return False


def _default_comfyui_search_roots() -> tuple[Path, ...]:
    """Return bounded, user-relevant roots; never scan an entire drive by default."""
    home = Path.home()
    candidates: list[Path] = [Path.cwd(), home]
    for name in ("Desktop", "Documents", "Downloads"):
        candidates.append(home / name)
    for variable in ("COMFYUI_PATH", "LOCALAPPDATA", "PROGRAMFILES"):
        value = os.environ.get(variable)
        if value:
            candidates.append(Path(value).expanduser())
    unique: dict[str, Path] = {}
    for candidate in candidates:
        try:
            if candidate.is_dir():
                resolved = candidate.resolve()
                unique.setdefault(str(resolved).casefold(), resolved)
        except (OSError, RuntimeError):
            continue
    return tuple(unique.values())


def discover_comfyui_installations(
    search_roots: Iterable[Path | str] | None = None,
    *,
    max_depth: int = 3,
) -> tuple[ComfyUIInstallation, ...]:
    """Find existing ComfyUI roots without importing, executing, or modifying them.

    Search is deliberately bounded and does not follow directory symlinks. When
    no roots are supplied, common user folders and explicit environment paths
    are checked; full-drive scans are never started implicitly.
    """
    if max_depth < 0:
        raise ValueError("max_depth must be zero or greater")
    roots = (
        _default_comfyui_search_roots()
        if search_roots is None
        else tuple(Path(item).expanduser() for item in search_roots)
    )
    found: dict[str, ComfyUIInstallation] = {}
    skipped = {
        "$recycle.bin", "system volume information", "node_modules",
        ".git", ".venv", "venv", "__pycache__", "appdata",
    }

    for search_root in roots:
        try:
            start = search_root.resolve(strict=True)
            if not start.is_dir():
                continue
        except (OSError, RuntimeError):
            continue

        pending: list[tuple[Path, int]] = [(start, 0)]
        visited: set[str] = set()
        while pending:
            current, depth = pending.pop()
            key = str(current).casefold()
            if key in visited:
                continue
            visited.add(key)
            if _is_comfyui_root(current):
                resolved = current.resolve()
                found.setdefault(
                    str(resolved).casefold(),
                    ComfyUIInstallation(
                        root=resolved,
                        models_dir=resolved / "models",
                        folder_paths_file=resolved / "folder_paths.py",
                    ),
                )
                continue
            if depth >= max_depth:
                continue
            try:
                children = sorted(current.iterdir(), key=lambda item: item.name.casefold())
            except OSError:
                continue
            for child in reversed(children):
                try:
                    if child.name.casefold() in skipped or child.is_symlink():
                        continue
                    if child.is_dir():
                        pending.append((child, depth + 1))
                except OSError:
                    continue

    return tuple(found[key] for key in sorted(found))


def scan_comfyui_models(
    comfyui_root: Path | str,
    *,
    directories: Mapping[str, Path | str | Sequence[Path | str]] | None = None,
) -> ModelScanResult:
    """Scan default ComfyUI model folders or an explicit custom directory map."""
    selected = default_model_directories(comfyui_root) if directories is None else directories
    return ModelScanner(selected).scan()
