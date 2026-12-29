import tempfile
import unittest
from pathlib import Path

from assets.animation.routines.newspaper_closeup import closeup_settings, render_newspaper_closeup


class NewspaperCloseupTests(unittest.TestCase):
    def test_default_closeup_is_short_and_landscape(self):
        settings = closeup_settings()
        self.assertEqual(settings["fps"], 24)
        self.assertEqual(settings["frame_count"], 38)
        self.assertEqual((settings["width"], settings["height"]), (768, 512))

    def test_duration_and_frame_rate_are_respected(self):
        settings = closeup_settings(2.0, 30)
        self.assertEqual(settings["frame_count"], 60)
        self.assertEqual(settings["fps"], 30)

    def test_render_creates_a_real_mp4_from_svg(self):
        svg = '''<svg xmlns="http://www.w3.org/2000/svg" width="300" height="400">
        <rect width="300" height="400" fill="#f3edda"/>
        <text x="20" y="80" font-size="32">TEST MASTHEAD</text>
        <text x="20" y="140" font-size="22">Market headline</text>
        </svg>'''
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "cover.svg"
            output = Path(folder) / "closeup.mp4"
            source.write_text(svg, encoding="utf-8")
            result = render_newspaper_closeup(source, output, duration_seconds=0.25, fps=8)
            self.assertEqual(result, output)
            self.assertGreater(output.stat().st_size, 1024)
            with output.open("rb") as stream:
                self.assertEqual(stream.read(8)[4:8], b"ftyp")
    def test_all_canonical_newspapers_render_to_mp4(self):
        root = Path(__file__).resolve().parents[1]
        assets = [
            "assets/animation/props/newspapers/lesole24ore.svg",
            "assets/animation/props/newspapers/porclemonde.svg",
            "assets/animation/props/newspapers/mdf.svg",
        ]
        with tempfile.TemporaryDirectory() as folder:
            for index, asset in enumerate(assets):
                output = Path(folder) / f"newspaper_{index}.mp4"
                result = render_newspaper_closeup(
                    root / asset, output, duration_seconds=0.25, fps=8,
                )
                self.assertEqual(result, output)
                self.assertGreater(output.stat().st_size, 1024)
                with output.open("rb") as stream:
                    self.assertEqual(stream.read(8)[4:8], b"ftyp")
    def test_invalid_settings_are_rejected(self):
        with self.assertRaises(ValueError):
            closeup_settings(0, 24)
        with self.assertRaises(ValueError):
            closeup_settings(1, 0)


if __name__ == "__main__":
    unittest.main()
