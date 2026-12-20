import unittest

from core.horoscope_matching import (
    extract_chart_profile,
    validate_birth_profile,
    validate_matching_inputs,
)


def profile(**overrides):
    value = {
        "name": "A",
        "date": "1995-04-12",
        "time": "08:30",
        "place": "Kolkata, West Bengal, India",
        "latitude": 22.5726,
        "longitude": 88.3639,
        "timezone_id": "Asia/Kolkata",
    }
    value.update(overrides)
    return value


class HoroscopeMatchingFoundationTests(unittest.TestCase):
    def test_normalizes_time_and_optional_name(self):
        result = validate_birth_profile(profile(name="  "), "bride")
        self.assertEqual(result["time"], "08:30:00")
        self.assertEqual(result["name"], "")

    def test_validates_bride_and_groom_independently(self):
        pair = validate_matching_inputs(profile(), profile(date="1994-09-02"))
        self.assertEqual(pair["bride"]["date"], "1995-04-12")
        self.assertEqual(pair["groom"]["date"], "1994-09-02")

    def test_rejects_invalid_calendar_date(self):
        with self.assertRaisesRegex(ValueError, "calendar date"):
            validate_birth_profile(profile(date="1995-02-30"), "bride")

    def test_rejects_invalid_local_time(self):
        with self.assertRaisesRegex(ValueError, "local birth time"):
            validate_birth_profile(profile(time="25:10"), "groom")

    def test_requires_named_birthplace_and_resolved_coordinates(self):
        with self.assertRaisesRegex(ValueError, "birthplace"):
            validate_birth_profile(profile(place=" "), "bride")
        with self.assertRaisesRegex(ValueError, "verified birthplace"):
            validate_birth_profile(profile(latitude=None), "bride")

    def test_rejects_nonfinite_or_out_of_range_coordinates(self):
        for latitude in (float("nan"), float("inf"), 91, -91, True):
            with self.subTest(latitude=latitude):
                with self.assertRaises(ValueError):
                    validate_birth_profile(profile(latitude=latitude), "bride")

    def test_requires_iana_timezone_identifier(self):
        with self.assertRaisesRegex(ValueError, "IANA timezone"):
            validate_birth_profile(profile(timezone_id=""), "groom")

    def test_extracts_sidereal_chart_facts_without_inventing_score(self):
        chart = {
            "Vedic (Sidereal)": {
                "ascendant": "Cancer",
                "moon_sign": "Taurus",
                "nakshatra": "Rohini",
                "pada": 1,
                "positions": {"Moon": 42.5},
            }
        }
        result = extract_chart_profile(chart, "bride")
        self.assertEqual(result["nakshatra"], "Rohini")
        self.assertEqual(result["moon_longitude"], 42.5)
        self.assertNotIn("score", result)

    def test_rejects_incomplete_chart(self):
        with self.assertRaisesRegex(ValueError, "Vedic sidereal"):
            extract_chart_profile({}, "groom")

    def test_rejects_malformed_nested_sidereal_section_instead_of_falling_back(self):
        chart = {"systems": {"Vedic (Sidereal)": []}, "Vedic (Sidereal)": {
            "ascendant": "Cancer", "moon_sign": "Taurus", "nakshatra": "Rohini",
            "pada": 1, "positions": {"Moon": 42.5},
        }}
        with self.assertRaisesRegex(ValueError, "no valid Vedic sidereal section"):
            extract_chart_profile(chart, "bride")

    def test_empty_nested_sidereal_section_does_not_use_stale_top_level_chart(self):
        chart = {"systems": {"Vedic (Sidereal)": {}}, "Vedic (Sidereal)": {
            "ascendant": "Cancer", "moon_sign": "Taurus", "nakshatra": "Rohini",
            "pada": 2, "positions": {"Moon": 42.5},
        }}
        with self.assertRaisesRegex(ValueError, "missing required Moon or ascendant"):
            extract_chart_profile(chart, "bride")


if __name__ == "__main__":
    unittest.main()
