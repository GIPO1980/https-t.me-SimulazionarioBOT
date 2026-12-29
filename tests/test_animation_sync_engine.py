import json
import unittest
from pathlib import Path

from assets.animation.engine import CHARACTERS, AnimationRequest, build_prompt
from assets.animation.sync_engine import build_sync_timeline, SYNC_STATUS_DRAFT

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "assets/animation/test_vectors/fernand_dalio_first_sync_test.json"

CANONICAL = {
    "GIPO": "FTSE MIB",
    "ERMAO_VONTRY": "FTSE Italia Mid Cap",
    "DONROPLI_IVO": "S&P 500",
    "FERNAN_DALIO": "Dow Jones",
    "STEFAN_INHO": "Nasdaq Composite",
    "ELENA_ARUTTOB": "DAX 40",
    "GEORGE_COLOMBO": "EURO STOXX 50",
}


class SharedSyncEngineTests(unittest.TestCase):
    def test_all_eight_character_profiles_are_registered_and_have_real_master_paths(self):
        self.assertEqual(len(CHARACTERS), 8)
        self.assertEqual({name: CHARACTERS[name]["index"] for name in CANONICAL}, CANONICAL)
        self.assertIsNone(CHARACTERS["LA_TRANFA_DI_SPADE"]["index"])
        for name, profile in CHARACTERS.items():
            with self.subTest(character=name):
                if name == "LA_TRANFA_DI_SPADE":
                    self.assertEqual(profile["reference"], "https://raw.githubusercontent.com/GIPO1980/TranfyLAPdance/b7b51038fc734487dd7dbda378110fc3c256f3ab/TRANFY.jpg")
                    self.assertEqual(profile["reference_status"], "CANONICAL_EXTERNAL_MASTER")
                else:
                    self.assertTrue((ROOT / profile["reference"]).is_file(), profile["reference"])

    def test_ivo_role_is_prompted_and_fernan_render_fails_closed(self):
        ivo = build_prompt(AnimationRequest("DONROPLI_IVO", "MOV_IDLE"))
        fernan_profile = CHARACTERS["FERNAN_DALIO"]
        self.assertIn("S&P 500", ivo)
        self.assertEqual(fernan_profile["index"], "Dow Jones")
        self.assertFalse(fernan_profile["master_approved"])
        with self.assertRaisesRegex(ValueError, "approved master image is not archived"):
            build_prompt(AnimationRequest("FERNAN_DALIO", "MOV_IDLE"))

    def test_fernans_first_test_vector_merges_independent_tracks_on_one_clock(self):
        payload = json.loads(FIXTURE.read_text(encoding="utf-8"))
        timeline = build_sync_timeline(
            payload["character"], payload["duration_seconds"], payload["events"],
            fps=24, audio_reference=payload["audio_reference"],
            sync_status=payload["sync_status"],
        )
        self.assertEqual(timeline["character"], "FERNAN_DALIO")
        self.assertEqual(timeline["index"], "Dow Jones")
        self.assertEqual(timeline["frame_count"], 60)
        tracks = {event["track"] for event in timeline["events"]}
        self.assertEqual(tracks, {"mouth", "eyes", "blink", "expression", "camera"})
        self.assertEqual(timeline["sync_status"], SYNC_STATUS_DRAFT)
        self.assertFalse(timeline["render_allowed"])
        self.assertEqual(timeline["master_reference_status"], "PROVISIONAL_NOT_APPROVED_MASTER")
        self.assertTrue(timeline["qa_required"])

    def test_same_channel_overlap_is_rejected_as_a_conflict(self):
        events = [
            {"track":"mouth","channel":"mouth","start":0.0,"end":0.6,"value":"A"},
            {"track":"mouth","channel":"mouth","start":0.4,"end":0.8,"value":"O"},
        ]
        with self.assertRaisesRegex(ValueError, "Overlapping events"):
            build_sync_timeline("FERNAN_DALIO", 1.0, events)

    def test_events_outside_duration_and_unapproved_verified_status_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "after timeline duration"):
            build_sync_timeline("FERNAN_DALIO", 1.0, [
                {"track":"eyes","start":0.5,"end":1.1,"value":"wide"}
            ])
        with self.assertRaisesRegex(ValueError, "Unrecognized sync status"):
            build_sync_timeline("FERNAN_DALIO", 1.0, [], sync_status="SYNC_VERIFIED")


if __name__ == "__main__":
    unittest.main()
