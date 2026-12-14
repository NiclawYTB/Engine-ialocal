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


if __name__ == "__main__":
    unittest.main()
