from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from localai_engine.models import ModelScanner, default_model_directories


class ModelScannerTests(unittest.TestCase):
    def test_discovers_supported_models_by_comfyui_directory(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            checkpoint = root / "models" / "checkpoints" / "base.safetensors"
            lora = root / "models" / "loras" / "style.safetensors"
            vae = root / "models" / "vae" / "decoder.pt"
            controlnet = root / "models" / "t2i_adapter" / "depth.pth"
            text_encoder = root / "models" / "text_encoders" / "encoder.sft"
            diffusion_model = root / "models" / "unet" / "unet.pt2"
            for path in (checkpoint, lora, vae, controlnet, text_encoder, diffusion_model):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"model-data")

            result = ModelScanner(default_model_directories(root)).scan()

            self.assertEqual(
                [(model.category, model.name) for model in result.models],
                [
                    ("checkpoints", "base"),
                    ("controlnet", "depth"),
                    ("diffusion_models", "unet"),
                    ("loras", "style"),
                    ("text_encoders", "encoder"),
                    ("vae", "decoder"),
                ],
            )
            self.assertTrue(all(model.readable for model in result.models))
            self.assertEqual(result.models[0].size_bytes, len(b"model-data"))

    def test_reports_missing_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            missing = Path(temporary) / "missing"
            result = ModelScanner({"checkpoints": missing}).scan()
            self.assertEqual(result.models, ())
            self.assertEqual(len(result.directory_issues), 1)
            self.assertEqual(result.directory_issues[0].category, "checkpoints")

    def test_reports_empty_files_as_unreadable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "checkpoints"
            root.mkdir()
            (root / "empty.ckpt").write_bytes(b"")
            result = ModelScanner({"checkpoints": root}).scan()
            self.assertEqual(len(result.models), 1)
            self.assertFalse(result.models[0].readable)
            self.assertIn("empty", result.models[0].issue.lower())

    def test_ignores_unknown_extensions(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "loras"
            root.mkdir()
            (root / "notes.txt").write_text("not a model", encoding="utf-8")
            result = ModelScanner({"loras": root}).scan()
            self.assertEqual(result.models, ())

    def test_rejects_unknown_categories_and_relative_paths(self) -> None:
        with self.assertRaises(ValueError):
            ModelScanner({"unknown": Path("/tmp/models")})
        with self.assertRaises(ValueError):
            ModelScanner({"loras": "relative/models"})

    def test_does_not_follow_symlinked_directories(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "models"
            outside = base / "outside"
            root.mkdir()
            outside.mkdir()
            (outside / "secret.safetensors").write_bytes(b"outside")
            link = root / "linked"
            try:
                link.symlink_to(outside, target_is_directory=True)
            except (OSError, NotImplementedError):
                self.skipTest("Directory symlinks are unavailable on this platform")
            result = ModelScanner({"checkpoints": root}).scan()
            self.assertEqual(result.models, ())

    def test_scans_large_directory_without_loading_model_contents(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "checkpoints"
            root.mkdir()
            for index in range(250):
                (root / f"model-{index:04}.safetensors").write_bytes(b"x")
            result = ModelScanner({"checkpoints": root}).scan()
            self.assertEqual(len(result.models), 250)
            self.assertTrue(all(item.readable for item in result.models))
            self.assertEqual(
                [item.name for item in result.models],
                sorted(item.name for item in result.models),
            )

    def test_reports_outside_file_symlinks_as_unreadable(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "models"
            outside = base / "outside.safetensors"
            root.mkdir()
            outside.write_bytes(b"private")
            link = root / "outside.safetensors"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("File symlinks are unavailable on this platform")
            result = ModelScanner({"checkpoints": root}).scan()
            self.assertEqual(len(result.models), 1)
            self.assertFalse(result.models[0].readable)
            self.assertIn("outside", result.models[0].issue.lower())

    def test_diffusers_bundle_is_discovered_as_folder(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "models" / "diffusers"
            bundle = root / "sample-diffusion"
            bundle.mkdir(parents=True)
            (bundle / "model_index.json").write_text("{}", encoding="utf-8")
            result = ModelScanner({"diffusers": root}).scan()
            self.assertEqual(len(result.models), 1)
            self.assertEqual(result.models[0].extension, "folder")
            self.assertEqual(result.models[0].name, "sample-diffusion")
            self.assertTrue(result.models[0].readable)

    def test_diffusers_bundle_rejects_external_marker_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            root = base / "models" / "diffusers"
            bundle = root / "sample-diffusion"
            bundle.mkdir(parents=True)
            outside_marker = base / "external-model-index.json"
            outside_marker.write_text("{}", encoding="utf-8")
            marker = bundle / "model_index.json"
            try:
                marker.symlink_to(outside_marker)
            except (OSError, NotImplementedError):
                self.skipTest("File symlinks are unavailable on this platform")

            result = ModelScanner({"diffusers": root}).scan()

            self.assertEqual(len(result.models), 1)
            model = result.models[0]
            self.assertFalse(model.readable)
            self.assertIn("outside", model.issue.lower())

    def test_scan_result_is_json_friendly(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "loras"
            root.mkdir()
            (root / "style.safetensors").write_bytes(b"weights")
            payload = ModelScanner({"loras": root}).scan().to_dict()
            self.assertEqual(payload["models"][0]["category"], "loras")
            self.assertIsInstance(payload["models"][0]["path"], str)

    def test_discovers_existing_comfyui_root(self) -> None:
        from localai_engine.models import discover_comfyui_installations

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "ComfyUI"
            (root / "models").mkdir(parents=True)
            (root / "main.py").write_text("# marker", encoding="utf-8")
            (root / "folder_paths.py").write_text("# marker", encoding="utf-8")
            found = discover_comfyui_installations([Path(temporary)], max_depth=2)
            self.assertEqual(len(found), 1)
            self.assertEqual(found[0].root, root.resolve())
            self.assertEqual(found[0].models_dir, root.resolve() / "models")

    def test_rejects_negative_discovery_depth(self) -> None:
        from localai_engine.models import discover_comfyui_installations

        with self.assertRaises(ValueError):
            discover_comfyui_installations([], max_depth=-1)

    def test_windows_drive_paths_are_accepted_on_windows(self) -> None:
        import os

        if os.name != "nt":
            self.skipTest("Windows drive-path semantics require Windows")
        scanner = ModelScanner({"checkpoints": r"C:\\AI\\ComfyUI\\models\\checkpoints"})
        self.assertIsNotNone(scanner)

    def test_malformed_weight_is_only_reported_as_readable_not_valid(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "checkpoints"
            root.mkdir()
            (root / "broken.safetensors").write_bytes(b"not a safetensors header")
            result = ModelScanner({"checkpoints": root}).scan()
            self.assertEqual(len(result.models), 1)
            # readable means basic filesystem access only; no weight parser runs.
            self.assertTrue(result.models[0].readable)

    def test_reports_permission_error_without_dropping_model(self) -> None:
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "loras"
            root.mkdir()
            (root / "private.safetensors").write_bytes(b"weights")
            with patch.object(Path, "open", side_effect=PermissionError("access denied")):
                result = ModelScanner({"loras": root}).scan()
            self.assertEqual(len(result.models), 1)
            self.assertFalse(result.models[0].readable)
            self.assertIn("access denied", result.models[0].issue.lower())


if __name__ == "__main__":
    unittest.main()
