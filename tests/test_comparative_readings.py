import unittest
from datetime import date
from core.comparative_readings import calculate_numerology, compare_palms, palm_input_status

class ComparativeReadingTests(unittest.TestCase):
    def test_six_numerology_lenses_returned(self):
        result = calculate_numerology("Ada Lovelace", date(1815, 12, 10))
        self.assertGreaterEqual(len(result), 8)
        self.assertIn("Pythagorean", result)
        self.assertIn("Chinese Lo Shu Grid", result)
        self.assertIn("Pythagorean Extended", result)
        self.assertIn("Birth Weekday Numerology", result)
        self.assertEqual(len(result["Pythagorean Extended"]["pinnacles"]), 4)
        self.assertEqual(len(result["Pythagorean Extended"]["challenges"]), 4)

    def test_native_script_name_keeps_birth_date_methods(self):
        result = calculate_numerology("বাংলা", date(2000, 1, 1))
        self.assertEqual(result["Pythagorean"]["life_path"], 4)
        self.assertIsNone(result["Pythagorean"]["expression"])
        self.assertIsNone(result["Chaldean"]["name_number"])
        self.assertGreaterEqual(len(result), 8)

    def test_both_hands_kept_separate(self):
        left = {"hand_shape":"Earth","life_line":"deep"}
        right = {"hand_shape":"Air","life_line":"light"}
        result = compare_palms(left, right)
        self.assertEqual(len(result), 6)
        self.assertEqual(result["Western Cheiromancy"]["left"]["hand_shape"], "Earth")
        self.assertEqual(result["Western Cheiromancy"]["right"]["hand_shape"], "Air")

    def test_missing_optional_mounts_are_allowed(self):
        result = compare_palms({"life_line":"deep"}, {"life_line":"light"})
        self.assertEqual(result["Western Cheiromancy"]["left"]["mounts"], [])
        self.assertEqual(result["Western Cheiromancy"]["right"]["mounts"], [])

    def test_invalid_observation_rejected(self):
        with self.assertRaises(ValueError):
            compare_palms({"life_line":"predicts illness"}, {})

    def test_status_does_not_claim_missing_hand_was_read(self):
        status = palm_input_status({"life_line":"deep"}, {})
        self.assertFalse(status["ready"])
        self.assertFalse(status["right_provided"])

if __name__ == "__main__":
    unittest.main()
