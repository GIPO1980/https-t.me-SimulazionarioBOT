import sys
import tempfile
from contextlib import nullcontext
import types
import unittest
from pathlib import Path
from unittest.mock import patch

from assets.animation.providers.colab_ltx import (
    provider_prompt, render_with_pipeline, validate_video,
)


class FakePipeline:
    def __init__(self):
        self.kwargs = None

    def __call__(self, **kwargs):
        self.kwargs = kwargs
        return types.SimpleNamespace(frames=[["frame-1", "frame-2"]])


class ColabLtxAdapterTests(unittest.TestCase):
    def test_provider_prompt_removes_local_paths_and_voice_file(self):
        raw = (
            "CHARACTER: GIPO\n"
            "REFERENCE IMAGE: assets/characters/GIPO/master.jpg\n"
            "IDENTITY LOCK: preserve exact face\n"
            "ACTION (5 seconds): blink naturally\n"
            "CHARACTER VOICE REFERENCE FILE: voice.opus"
        )
        result = provider_prompt(raw)
        self.assertNotIn("assets/characters", result)
        self.assertNotIn("voice.opus", result)
        self.assertIn("IDENTITY LOCK", result)
        self.assertIn("blink naturally", result)

    def test_validate_rejects_non_mp4(self):
        with tempfile.TemporaryDirectory() as folder:
            bad = Path(folder) / "bad.mp4"
            bad.write_bytes(b"not an mp4 file" * 100)
            with self.assertRaises(RuntimeError):
                validate_video(bad)

    def test_render_exports_and_validates_mp4_with_fake_dependencies(self):
        fake_pipeline = FakePipeline()
        fake_torch = types.SimpleNamespace(
            Generator=lambda **kwargs: types.SimpleNamespace(
                manual_seed=lambda seed: ("generator", seed)
            ),
            inference_mode=nullcontext,
            cuda=types.SimpleNamespace(is_available=lambda: False),
        )
        fake_diffusers_utils = types.ModuleType("diffusers.utils")

        def fake_export(frames, filename, fps):
            Path(filename).write_bytes(b"\x00\x00\x00\x18ftypisom" + b"0" * 2048)

        fake_diffusers_utils.export_to_video = fake_export
        fake_diffusers = types.ModuleType("diffusers")
        fake_diffusers.utils = fake_diffusers_utils
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "clip.mp4"
            with patch.dict(sys.modules, {
                "torch": fake_torch,
                "diffusers": fake_diffusers,
                "diffusers.utils": fake_diffusers_utils,
            }):
                result = render_with_pipeline(
                    pipeline=fake_pipeline, image=object(),
                    prompt="A character waves.", output_path=output,
                )
            self.assertEqual(result, output)
            self.assertEqual(fake_pipeline.kwargs["prompt"], "A character waves.")
            self.assertEqual(fake_pipeline.kwargs["num_frames"], 49)
            self.assertEqual(fake_pipeline.kwargs["guidance_scale"], 1.0)

    def test_rejects_invalid_frame_count_before_importing_gpu_libraries(self):
        with self.assertRaises(ValueError):
            render_with_pipeline(
                pipeline=FakePipeline(), image=object(), prompt="x",
                output_path="unused.mp4", num_frames=24,
            )


if __name__ == "__main__":
    unittest.main()
