import unittest

from core.kundali_house_placement import cusp_house, whole_sign_house


class HousePlacementTests(unittest.TestCase):
    def test_whole_sign_house_wraps_at_zodiac_boundary(self):
        self.assertEqual(whole_sign_house(359.9, 0.1), 12)
        self.assertEqual(whole_sign_house(0.0, 330.0), 2)

    def test_whole_sign_uses_sign_not_exact_degree(self):
        self.assertEqual(whole_sign_house(59.99, 30.01), 1)
        self.assertEqual(whole_sign_house(60.01, 30.01), 2)

    def test_cusp_house_handles_wraparound(self):
        cusps = [330, 0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300]
        self.assertEqual(cusp_house(359.9, cusps), 1)
        self.assertEqual(cusp_house(0, cusps), 2)

    def test_exact_cusp_belongs_to_house_starting_there(self):
        cusps = list(range(0, 360, 30))
        self.assertEqual(cusp_house(60, cusps), 3)

    def test_rejects_duplicate_or_wrong_length_cusps(self):
        with self.assertRaises(ValueError):
            cusp_house(10, [0] * 12)
        with self.assertRaises(ValueError):
            cusp_house(10, [0, 30])

    def test_rejects_non_finite_coordinates(self):
        with self.assertRaises(ValueError):
            whole_sign_house(float("nan"), 0)


if __name__ == "__main__":
    unittest.main()
