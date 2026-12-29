import unittest

from assets.animation.routines.newspaper import (
    build_newspaper_prompt, newspaper_sequence,
)


class NewspaperRoutineTests(unittest.TestCase):
    """Regression tests for the shared three-paper scene sequence."""
    maxDiff = None
    def test_sequence_has_three_canonical_readers_in_order(self):
        shots = newspaper_sequence()
        self.assertEqual(
            [shot.character for shot in shots],
            ["GIPO", "DONROPLI_IVO", "FERNAN_DALIO"],
        )
        self.assertEqual(
            [shot.newspaper for shot in shots],
            ["LeSòle24ore", "PorcLeMonde", "MdF"],
        )
        self.assertEqual([shot.order for shot in shots], [1, 2, 3])
        self.assertTrue(all(shot.asset.endswith(".svg") for shot in shots))

    def test_approved_readers_use_shared_motion_and_fernan_fails_closed(self):
        for shot in newspaper_sequence():
            if shot.character == "FERNAN_DALIO":
                with self.assertRaisesRegex(ValueError, "approved master image is not archived"):
                    build_newspaper_prompt(shot)
                continue
            prompt = build_newspaper_prompt(shot)
            self.assertIn(shot.newspaper, prompt)
            self.assertIn("ACTION (4 seconds)", prompt)
            self.assertIn("one physical newspaper", prompt)
            self.assertIn("no additional people", prompt.lower())
            self.assertIn("turn one page naturally", prompt)

    def test_newspaper_artwork_files_exist(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        for shot in newspaper_sequence():
            artwork = root / shot.asset
            self.assertTrue(artwork.is_file(), str(artwork))
            self.assertIn("<svg", artwork.read_text(encoding="utf-8"))

    def test_newspaper_assignments_do_not_cross(self):
        mapping = {shot.character: shot.newspaper for shot in newspaper_sequence()}
        self.assertEqual(mapping["GIPO"], "LeSòle24ore")
        self.assertEqual(mapping["DONROPLI_IVO"], "PorcLeMonde")
        self.assertEqual(mapping["FERNAN_DALIO"], "MdF")


if __name__ == "__main__":
    unittest.main()
