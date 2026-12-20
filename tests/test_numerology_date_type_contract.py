import unittest
from datetime import date, datetime

from core.comparative_readings import calculate_numerology


class NumerologyDateTypeContractTests(unittest.TestCase):
    def test_date_objects_are_accepted(self):
        result = calculate_numerology("Ada", date(2000, 1, 1), date(2026, 12, 21))
        self.assertEqual(result["Pythagorean Extended"]["reference_date"], "2026-12-21")

    def test_datetime_is_rejected_as_birth_date(self):
        with self.assertRaises(TypeError):
            calculate_numerology("Ada", datetime(2000, 1, 1), date(2026, 12, 21))

    def test_non_iso_and_ambiguous_dates_are_rejected(self):
        for value in ("01/02/2000", "2000-1-1", "2000-02-30"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                calculate_numerology("Ada", value, "2026-12-21")


if __name__ == "__main__":
    unittest.main()
