import unittest

from core.kundali_validation import CLASSICAL_PLANETS, validate_kundali_chart


def valid_chart():
    return {
        "ascendant": 120.0,
        "julian_day": 2451545.0,
        "ayanamsa": 23.5,
        "positions": {planet: 10.0 for planet in CLASSICAL_PLANETS},
    }


class KundaliChartValidationTests(unittest.TestCase):
    def test_complete_chart_is_accepted(self):
        result = validate_kundali_chart(valid_chart())
        self.assertTrue(result["valid"])
        self.assertEqual(result["planet_count"], 7)

    def test_missing_chart_field_is_rejected(self):
        chart = valid_chart()
        del chart["ayanamsa"]
        with self.assertRaises(ValueError):
            validate_kundali_chart(chart)

    def test_boolean_is_not_accepted_as_numeric_ascendant(self):
        chart = valid_chart()
        chart["ascendant"] = True
        with self.assertRaises(ValueError):
            validate_kundali_chart(chart)

    def test_out_of_range_planet_longitude_is_rejected(self):
        chart = valid_chart()
        chart["positions"]["Mars"] = 360.0
        with self.assertRaisesRegex(ValueError, "Mars"):
            validate_kundali_chart(chart)

    def test_non_finite_julian_day_is_rejected(self):
        chart = valid_chart()
        chart["julian_day"] = float("nan")
        with self.assertRaisesRegex(ValueError, "julian_day"):
            validate_kundali_chart(chart)


if __name__ == "__main__":
    unittest.main()
