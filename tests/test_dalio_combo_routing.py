import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / (
    "assets/characters/FERNAN_DALIO/ANIMATIONS/"
    "02_CHE_FINE_CHE_HAI_FATTO_MAMMA_MIA_OH/combo_manifest.json"
)
SCENE_CATALOG_PATH = ROOT / "assets/episode_builder/scene_catalog.json"


class DalioMammaMiaRoutingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
        cls.catalog = json.loads(SCENE_CATALOG_PATH.read_text(encoding="utf-8"))

    def test_video_asset_exists_at_declared_repository_path(self):
        video = ROOT / self.manifest["asset_path"]
        self.assertTrue(video.is_file(), str(video))
        self.assertGreater(video.stat().st_size, 0)

    def test_combo_is_routed_to_sync_playback_only_not_a_generator(self):
        routing = self.manifest["routing"]
        self.assertEqual(routing["orchestrator"], "SYNC_SCENE_ROUTER")
        self.assertEqual(routing["execution_mode"], "PLAYBACK_ONLY")
        self.assertIsNone(routing["generation_provider"])
        self.assertEqual(routing["animation_engine"], "NONE_PRE_RENDERED")
        self.assertEqual(routing["lip_sync_engine"], "NONE_ALREADY_RENDERED")

    def test_embedded_audio_and_visual_tracks_are_exclusive(self):
        audio = self.manifest["audio"]
        self.assertEqual(audio["source"], "EMBEDDED_IN_MP4")
        self.assertFalse(audio["attach_external_audio"])
        policy = self.manifest["conflict_policy"]
        self.assertTrue(policy["block_provider_regeneration"])
        self.assertTrue(policy["block_parallel_character_animation"])
        self.assertTrue(policy["block_external_lipsync"])
        self.assertTrue(policy["block_duplicate_audio"])

    def test_scene_catalog_has_one_dedicated_dalio_combo_route(self):
        routes = [
            scene for scene in self.catalog["scene_templates"]
            if scene.get("id") == "FERNAN_MAMMA_MIA_PRE_RENDERED"
        ]
        self.assertEqual(len(routes), 1)
        route = routes[0]
        self.assertEqual(route["character"], "FERNAN_DALIO")
        self.assertEqual(route["asset_id"], self.manifest["asset_id"])
        self.assertEqual(route["execution_mode"], "PLAYBACK_ONLY")
        self.assertIsNone(route["provider"])
        self.assertEqual(route["audio"], "embedded_exclusive")

    def test_trigger_excludes_no_trade_and_scanner_errors(self):
        forbidden = set(self.manifest["trigger_policy"]["forbidden"])
        self.assertIn("NO_TRADE", forbidden)
        self.assertIn("EMPTY_SCANNER", forbidden)
        self.assertIn("MISSING_DATA", forbidden)
        self.assertIn("GENERIC_ERROR", forbidden)


if __name__ == "__main__":
    unittest.main()
