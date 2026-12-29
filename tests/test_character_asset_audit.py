import unittest
from pathlib import Path

from assets.animation.engine import CHARACTERS
from tools.audit_character_assets import audit_character_assets
from tools.build_character_variants import MASTERS, REMOTE_MASTERS, PENDING_REFERENCES

ROOT = Path(__file__).resolve().parents[1]


class CharacterAssetAuditTests(unittest.TestCase):
    def test_all_eight_character_references_are_explicit_and_auditable(self):
        report = audit_character_assets()
        self.assertEqual(report["characters_count"], 8)
        self.assertIn("NOT_ARTISTIC_STYLE_APPROVAL", report["status"])
        fernan = next(asset for asset in report["assets"] if asset["character"] == "FERNAN_DALIO")
        self.assertFalse(fernan["master_approved"])
        self.assertEqual(fernan["reference_status"], "PROVISIONAL_NOT_APPROVED_MASTER")
        tranfy = next(asset for asset in report["assets"] if asset["character"] == "LA_TRANFA_DI_SPADE")
        self.assertEqual(tranfy["reference_kind"], "PINNED_EXTERNAL_URL")
        self.assertEqual(tranfy["verification"], "URL_PINNED_NOT_FETCHED")
        self.assertEqual(tranfy["master_reference"], REMOTE_MASTERS["LA_TRANFA_DI_SPADE"])
        self.assertIsNone(tranfy["sha256"])
        for asset in report["assets"]:
            with self.subTest(character=asset["character"]):
                self.assertEqual(asset["master_policy"], "READ_ONLY_NO_STYLIZATION")
                if asset["reference_kind"] == "LOCAL_FILE":
                    self.assertGreater(asset["width"], 0)
                    self.assertGreater(asset["height"], 0)
                    self.assertEqual(len(asset["sha256"]), 64)
                    self.assertEqual(asset["verification"], "LOCAL_FILE_HASHED")

    def test_fernans_available_image_is_provisional_and_render_is_blocked(self):
        profile = CHARACTERS["FERNAN_DALIO"]
        self.assertEqual(profile["reference"], "assets/characters/FERNAN_DALIO/rayDalio.jpeg")
        self.assertFalse(profile["master_approved"])
        self.assertEqual(profile["reference_status"], "PROVISIONAL_NOT_APPROVED_MASTER")
        self.assertTrue((ROOT / profile["reference"]).is_file())
        self.assertTrue((ROOT / "assets/characters/FERNAN_DALIO/COMBO_ODDDIOO.mp3").is_file())

    def test_zoom_variant_builder_uses_all_available_approved_references(self):
        self.assertEqual(len(MASTERS), 6)
        self.assertEqual(len(REMOTE_MASTERS), 1)
        self.assertNotIn("FERNAN_DALIO", MASTERS)
        self.assertIn("FERNAN_DALIO", PENDING_REFERENCES)
        self.assertEqual(set(MASTERS) | set(REMOTE_MASTERS), set(CHARACTERS) - set(PENDING_REFERENCES))
        for name, relative_path in MASTERS.items():
            with self.subTest(character=name):
                self.assertEqual(relative_path, CHARACTERS[name]["reference"])
                self.assertTrue((ROOT / relative_path).is_file())
        self.assertEqual(REMOTE_MASTERS["LA_TRANFA_DI_SPADE"], CHARACTERS["LA_TRANFA_DI_SPADE"]["reference"])

    def test_shared_style_contract_exists_and_preserves_originals(self):
        contract = (ROOT / "assets/animation/CHARACTER_STYLE_HARMONIZATION.md").read_text(encoding="utf-8")
        self.assertIn("not permission to redraw or overwrite approved masters", contract)
        self.assertIn("Full visual harmonization is **not yet approved**", contract)


if __name__ == "__main__":
    unittest.main()
