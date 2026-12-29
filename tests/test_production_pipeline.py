import json
import tempfile
import unittest
from pathlib import Path
from assets.production.pipeline import ProductionManifest, build_asset_manifest, preflight, sha256_file

class ProductionPipelineTests(unittest.TestCase):
    def test_manifest_round_trip_and_missing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            output = root / "clip.mp4"
            output.write_bytes(b"fake-video")
            manifest = ProductionManifest(root / "manifest.json")
            manifest.set_stage("render", "complete", [output])
            self.assertTrue(manifest.is_complete("render", [output]))
            output.unlink()
            self.assertFalse(manifest.is_complete("render", [output]))
            restored = ProductionManifest(root / "manifest.json")
            self.assertEqual(restored.data["stages"]["render"]["status"], "complete")

    def test_manifest_rejects_unknown_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = ProductionManifest(Path(tmp) / "manifest.json")
            with self.assertRaises(ValueError):
                manifest.set_stage("x", "done")

    def test_checksum_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            asset = root / "sample.bin"
            asset.write_bytes(b"SIMULazionario")
            result = build_asset_manifest([asset], root)
            self.assertEqual(result["files"][0]["sha256"], sha256_file(asset))
            self.assertEqual(result["files"][0]["path"], "sample.bin")

    def test_preflight_on_repository(self):
        root = Path(__file__).resolve().parents[1]
        result = preflight(root)
        self.assertTrue(result["ready"])
        self.assertEqual(len(result["characters"]), 7)
        self.assertTrue(all(item["folder_exists"] for item in result["characters"].values()))

if __name__ == "__main__":
    unittest.main()
