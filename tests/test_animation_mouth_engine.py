import unittest
from assets.animation.mouth_engine import grapheme_groups, draft_cues, cues_from_phonemes


class MouthEngineTests(unittest.TestCase):
    def test_italian_digraphs_are_grouped_before_letters(self):
        groups = grapheme_groups("CHI GHI GLI GN QU")
        self.assertEqual(groups[0:3], ["K", "REST", "G"])
        self.assertIn("L", groups)
        self.assertIn("N", groups)
        self.assertIn("Q", groups)

    def test_preview_cues_cover_exact_duration(self):
        cues = draft_cues("PREVISIONE DEL MERCATO", 4.25)
        self.assertTrue(cues)
        self.assertEqual(cues[0].start, 0.0)
        self.assertEqual(cues[-1].end, 4.25)
        self.assertTrue(all(c.end >= c.start for c in cues))

    def test_external_phoneme_alignment_maps_to_shared_visemes(self):
        cues = cues_from_phonemes([(0.0, 0.1, "M"), (0.1, 0.3, "A")])
        self.assertEqual([c.viseme for c in cues], ["CLOSED", "OPEN_A"])

    def test_unknown_language_frontend_is_explicit(self):
        with self.assertRaises(ValueError):
            grapheme_groups("hello", "en")


if __name__ == "__main__":
    unittest.main()
