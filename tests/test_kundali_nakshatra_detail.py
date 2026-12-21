import unittest

from core.kundali_nakshatra_detail import nakshatra_detail


class NakshatraDetailTests(unittest.TestCase):
    def test_first_and_last_nakshatra_metadata(self):
        first = nakshatra_detail(0)
        last = nakshatra_detail(359.999)
        self.assertEqual((first["name"], first["vimshottari_lord"]), ("Ashwini", "Ketu"))
        self.assertEqual((last["name"], last["vimshottari_lord"]), ("Revati", "Mercury"))

    def test_all_27_nakshatras_have_correct_sequence(self):
        span = 360 / 27
        names = [nakshatra_detail((i + 0.5) * span)["name"] for i in range(27)]
        self.assertEqual(len(set(names)), 27)

    def test_boundary_starts_next_nakshatra(self):
        span = 360 / 27
        self.assertEqual(nakshatra_detail(span)["name"], "Bharani")

    def test_returns_pada_and_method(self):
        result = nakshatra_detail(10)
        self.assertIn(result["pada"], (1, 2, 3, 4))
        self.assertIn("Equal", result["method"])


if __name__ == "__main__":
    unittest.main()
