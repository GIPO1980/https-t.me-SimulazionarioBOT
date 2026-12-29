"""Contract tests for the reusable character-evolution workflow."""

from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
RULE = ROOT / "assets/animation/EVOLUTION_TEMPLATE_WORKFLOW.md"
FERNAN = ROOT / "assets/animation/movements/FERNAN_COMBO_ODDIO.md"
BOARD = ROOT / "assets/animation/COMBO_PRODUCTION_BOARD.md"


class AnimationEvolutionContractTests(unittest.TestCase):
    def test_shared_rule_requires_visual_storyboards_and_free_editing_pipeline(self):
        text = RULE.read_text(encoding="utf-8").lower()
        for required in ("pillow", "opencv", "ffmpeg", "google colab", "storyboard",
                         "approvato", "combo_", "nessuna falsa approvazione"):
            with self.subTest(required=required):
                self.assertIn(required, text)

    def test_fernan_spec_declares_all_four_evolution_stages(self):
        text = FERNAN.read_text(encoding="utf-8")
        for stage in ("PRESSIONE", "PANICO", "ROTTURA", "ESPLOSIONE"):
            with self.subTest(stage=stage):
                self.assertIn(stage, text)

    def test_fernan_spec_does_not_claim_storyboard_or_render_is_complete(self):
        text = FERNAN.read_text(encoding="utf-8").lower()
        self.assertIn("storyboard", text)
        self.assertIn("non ancora archiviato", text)
        self.assertIn("ancora da completare", text)

    def test_storyboard_folder_and_frame_naming_are_standardized(self):
        text = RULE.read_text(encoding="utf-8")
        self.assertIn("assets/animation/storyboards/<PERSONAGGIO>/<MOVIMENTO>/", text)
        self.assertIn("01_start.png", text)
        self.assertIn("04_release.png", text)

    def test_combo_board_tracks_all_eight_characters_and_free_pipeline(self):
        text = BOARD.read_text(encoding="utf-8")
        for name in ("FERNAN", "GIPO", "GEORGE COLOMBO", "STEFAN INHO",
                     "ELENA ARUTTOB", "LA TRANFA", "ERMAO", "DONROPLI"):
            with self.subTest(name=name):
                self.assertIn(name, text)
        self.assertIn("FFmpeg", text)
        self.assertIn("Pillow", text)

    def test_fernan_audio_uses_combo_prefix(self):
        text = FERNAN.read_text(encoding="utf-8")
        self.assertIn("COMBO_ODDDIOO.mp3", text)
        self.assertNotIn("COMBO_COMBO_ODDDIOO.mp3", text)


if __name__ == "__main__":
    unittest.main()
