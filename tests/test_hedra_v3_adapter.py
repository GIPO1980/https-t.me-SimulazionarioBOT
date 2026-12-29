import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

from assets.animation.providers.hedra_v3 import (
    HedraV3Client, validate_inputs, generate_character_video,
)


class HedraV3AdapterTests(unittest.TestCase):
    def test_requires_existing_inputs_and_supported_contract(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "face.png"
            audio = Path(tmp) / "voice.mp3"
            image.write_bytes(b"image")
            audio.write_bytes(b"audio")
            self.assertEqual(validate_inputs(image, audio, "540p", "16:9"), (image, audio))
            with self.assertRaises(ValueError):
                validate_inputs(image, audio, "360p", "16:9")

    def test_paid_generation_is_opt_in(self):
        with tempfile.TemporaryDirectory() as tmp:
            image = Path(tmp) / "face.png"
            audio = Path(tmp) / "voice.mp3"
            image.write_bytes(b"image")
            audio.write_bytes(b"audio")
            with self.assertRaises(PermissionError):
                generate_character_video(image, audio, Path(tmp) / "out.mp4", "Speak clearly")

    def test_api_key_is_required_and_uses_v3_key_scheme(self):
        with self.assertRaises(ValueError):
            HedraV3Client(api_key="not-a-valid-key")
        client = HedraV3Client(api_key="key-id:secret")
        self.assertEqual(client.headers["Authorization"], "Key key-id:secret")


if __name__ == "__main__":
    unittest.main()
