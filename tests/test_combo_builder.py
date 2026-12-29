"""Tests for the deterministic COMBO FFmpeg renderer."""
from pathlib import Path
import importlib.util
import json
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "assets/animation/tools/build_combo.py"
SPEC = importlib.util.spec_from_file_location("build_combo", MODULE_PATH)
build_combo_module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_combo_module)


class ComboBuilderTests(unittest.TestCase):
    def test_rejects_missing_or_inconsistent_frames(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            Image.new("RGB", (320, 180)).save(folder / "frame_00001.png")
            Image.new("RGB", (640, 360)).save(folder / "frame_00002.png")
            with self.assertRaises(ValueError):
                build_combo_module.probe_frames(build_combo_module.frame_files(folder))

    def test_audio_delay_is_derived_from_event_frame_and_fps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = root / "frames"
            frames.mkdir()
            Image.new("RGB", (320, 180)).save(frames / "frame_00001.png")
            Image.new("RGB", (320, 180)).save(frames / "frame_00002.png")
            audio = root / "COMBO_TEST.opus"
            audio.write_bytes(b"test")
            output = root / "out"

            with patch.object(build_combo_module.shutil, "which", return_value="/usr/bin/ffmpeg"), \
                 patch.object(build_combo_module, "run") as mocked_run:
                result = build_combo_module.build_combo(
                    frames, audio, output, "COMBO_TEST", event_frame=1, fps=24, height=360
                )

            self.assertEqual(result["audio_delay_ms"], 42)
            self.assertEqual(result["event_frame_zero_based"], 1)
            self.assertEqual(mocked_run.call_count, 2)
            self.assertTrue((output / "manifest.json").is_file())
            manifest = json.loads((output / "manifest.json").read_text(encoding="utf-8"))
            self.assertEqual(manifest["mp4_video_codec"], "h264")
            self.assertEqual(manifest["mp4_audio_codec"], "aac")

    def test_rejects_event_frame_outside_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            frames = root / "frames"
            frames.mkdir()
            for index in (1, 2):
                Image.new("RGB", (320, 180)).save(frames / f"frame_{index:05d}.png")
            audio = root / "COMBO_TEST.opus"
            audio.write_bytes(b"test")
            with patch.object(build_combo_module.shutil, "which", return_value="/usr/bin/ffmpeg"):
                with self.assertRaises(ValueError):
                    build_combo_module.build_combo(
                        frames, audio, root / "out", "COMBO_TEST", event_frame=2
                    )


if __name__ == "__main__":
    unittest.main()
