import unittest

from core.unified_reading import NUMBER_LORDS, build_cross_system_remedies


class UnifiedNumerologyRemedyTests(unittest.TestCase):
    def test_all_nine_ank_jyotish_number_lords_are_present(self):
        self.assertEqual(
            NUMBER_LORDS,
            {
                1: "Sun", 2: "Moon", 3: "Jupiter", 4: "Rahu", 5: "Mercury",
                6: "Venus", 7: "Ketu", 8: "Saturn", 9: "Mars",
            },
        )

    def test_only_indian_ank_jyotish_numbers_are_used_for_graha_matching(self):
        numerology = {
            "Pythagorean": {"life_path": 1},
            "Indian Ank Jyotish (birth-number layer)": {"moolank": 8, "bhagyank": 4},
            "Hebrew Gematria": {"total": 1},
        }
        candidates = [
            {"planet": "Sun", "yantra": "Sun Yantra"},
            {"planet": "Saturn", "yantra": "Saturn Yantra"},
            {"planet": "Rahu", "yantra": "Rahu Yantra"},
        ]
        rows = build_cross_system_remedies(numerology, {}, candidates)
        matched = {row["planet"] for row in rows if row["numerology_association"]}
        self.assertEqual(matched, {"Saturn", "Rahu"})
        self.assertTrue(all("numerology_remedy_basis" in row for row in rows))


if __name__ == "__main__":
    unittest.main()
