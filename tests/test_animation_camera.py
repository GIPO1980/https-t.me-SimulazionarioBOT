import unittest

from assets.animation.camera import ZOOM_PROFILES, camera_transform


class CameraZoomTests(unittest.TestCase):
    def test_six_reusable_profiles_exist(self):
        self.assertEqual(len(ZOOM_PROFILES), 6)

    def test_zoom_in_starts_wide_and_ends_at_profile_scale(self):
        for name, profile in ZOOM_PROFILES.items():
            with self.subTest(profile=name):
                first = camera_transform(name, 0, 25, "in")
                last = camera_transform(name, 24, 25, "in")
                self.assertEqual(first["scale"], 1.0)
                self.assertAlmostEqual(last["scale"], profile.scale)

    def test_zoom_out_reverses_zoom_in_endpoints(self):
        for name, profile in ZOOM_PROFILES.items():
            with self.subTest(profile=name):
                first = camera_transform(name, 0, 25, "out")
                last = camera_transform(name, 24, 25, "out")
                self.assertAlmostEqual(first["scale"], profile.scale)
                self.assertEqual(last["scale"], 1.0)

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            camera_transform("missing", 0, 10)
        with self.assertRaises(ValueError):
            camera_transform("face_close", 0, 1)
        with self.assertRaises(ValueError):
            camera_transform("face_close", 10, 10)


if __name__ == "__main__":
    unittest.main()
