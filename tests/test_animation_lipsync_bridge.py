import json
import tempfile
import unittest
from pathlib import Path

from assets.animation.providers.lipsync_bridge import (
    build_frame_timeline, load_rhubarb_cues, load_openfacefx_channels,
)


class LipsyncBridgeTests(unittest.TestCase):
    def test_reads_and_validates_rhubarb_cues(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "cues.json"
            p.write_text(json.dumps({"mouthCues": [
                {"start": 0.0, "end": 0.12, "value": "X"},
                {"start": 0.12, "end": 0.4, "value": "D"},
            ]}))
            cues = load_rhubarb_cues(p)
            self.assertEqual(len(cues), 2)
            self.assertEqual(cues[1]["rhubarb_shape"], "D")

    def test_rejects_overlapping_out_of_order_starts(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text(json.dumps({"mouthCues": [
                {"start": 0.3, "end": 0.5, "value": "A"},
                {"start": 0.1, "end": 0.2, "value": "B"},
            ]}))
            with self.assertRaises(ValueError):
                load_rhubarb_cues(p)

    def test_rejects_monotonic_but_overlapping_cues(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "overlap.json"
            p.write_text(json.dumps({"mouthCues": [
                {"start": 0.0, "end": 0.30, "value": "A"},
                {"start": 0.20, "end": 0.40, "value": "B"},
            ]}))
            with self.assertRaisesRegex(ValueError, "overlap"):
                load_rhubarb_cues(p)

    def test_rejects_zero_length_cue(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "zero.json"
            p.write_text(json.dumps({"mouthCues": [
                {"start": 0.20, "end": 0.20, "value": "A"},
            ]}))
            with self.assertRaisesRegex(ValueError, "Invalid Rhubarb cue interval"):
                load_rhubarb_cues(p)

    def test_frame_timeline_has_fixed_fps_and_smooth_curve_sampling(self):
        channels = {"aa": [[0.0, 0.0], [0.5, 1.0], [1.0, 0.0]],
                    "sil": [[0.0, 1.0], [0.5, 0.0], [1.0, 1.0]]}
        timeline = build_frame_timeline([], 1.0, channels, fps=24)
        self.assertEqual(timeline["frame_count"], 24)
        self.assertEqual(timeline["frames"][12]["viseme"], "aa")
        self.assertEqual(timeline["frames"][12]["sprite"], "OPEN_A")
        self.assertEqual(timeline["frames"][-1]["frame"], 23)

    def test_rejects_invalid_fps(self):
        with self.assertRaises(ValueError):
            build_frame_timeline([], 1.0, {}, fps=0)


if __name__ == "__main__":
    unittest.main()
