"""Tests for extended palmistry observations and conservative photo analysis."""
import tempfile
import unittest
from pathlib import Path

from core.palmistry_engine import (
    FINGERPRINT_TYPES, analyze_hand_observations, analyze_palm_photo,
    build_palmistry_analysis,
)


class PalmistryUpgradeTests(unittest.TestCase):
    def test_line_quality_mount_gradation_and_fingerprint_categories(self):
        result = analyze_hand_observations({
            "life_line_quality": "clear",
            "mount_jupiter": "prominent",
            "fingerprint_index": "ulnar_loop",
        })
        self.assertEqual(result["line_quality"]["life_line"], "clear")
        self.assertEqual(result["mount_gradation"]["Jupiter"], "prominent")
        self.assertEqual(result["fingerprints"]["index"], "ulnar_loop")
        self.assertIn("whorl", FINGERPRINT_TYPES)

    def test_hand_proportions_are_numeric_and_bounded(self):
        result = analyze_hand_observations({"palm_length_width_ratio": "1.72",
                                            "middle_finger_palm_ratio": 0.48})
        self.assertEqual(result["morphology"]["palm_length_width_ratio"], 1.72)
        with self.assertRaises(ValueError):
            analyze_hand_observations({"palm_length_width_ratio": 9})

    def test_invalid_school_or_fingerprint_values_are_rejected(self):
        with self.assertRaises(ValueError):
            analyze_hand_observations({"fingerprint_thumb": "unknown_pattern"})

    def test_photo_quality_analyser_reports_scope_without_claiming_line_recognition(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow unavailable")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "palm.png"
            Image.new("RGB", (400, 500), (180, 140, 120)).save(path)
            result = analyze_palm_photo(str(path))
            self.assertEqual(result["image_size"], [400, 500])
            self.assertIn("named palm-line recognition is not claimed", result["recognition_scope"])

    def test_bilateral_result_keeps_missing_photo_optional(self):
        result = build_palmistry_analysis({"life_line_quality": "clear"}, {})
        self.assertIn("left", result)
        self.assertNotIn("photo_quality", result["right"])


if __name__ == "__main__":
    unittest.main()
