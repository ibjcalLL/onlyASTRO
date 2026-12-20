import unittest

from core.horoscope_matching import (
    calculate_ashtakoota,
    validate_birth_profile,
)


def chart(moon_longitude):
    sign_names = (
        "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
        "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
    )
    nakshatras = (
        "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
        "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
        "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
        "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
        "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
        "Uttara Bhadrapada", "Revati",
    )
    return {
        "Vedic (Sidereal)": {
            "ascendant": "Cancer",
            "moon_sign": sign_names[int(moon_longitude // 30)],
            "nakshatra": nakshatras[int(moon_longitude / (360 / 27))],
            "pada": int(moon_longitude / (360 / 108)) % 4 + 1,
            "positions": {"Moon": moon_longitude},
        }
    }


def profile(**overrides):
    value = {
        "date": "1995-04-12", "time": "08:30",
        "place": "Kolkata, West Bengal, India",
        "latitude": 22.5726, "longitude": 88.3639,
        "timezone_id": "Asia/Kolkata",
    }
    value.update(overrides)
    return value


class AshtakootaScoringTests(unittest.TestCase):
    def test_birth_profile_accepts_iso_date_and_time(self):
        result = validate_birth_profile(profile(), "bride")
        self.assertEqual(result["date"], "1995-04-12")
        self.assertEqual(result["time"], "08:30:00")

    def test_birth_profile_rejects_invalid_iso_date(self):
        with self.assertRaisesRegex(ValueError, "YYYY-MM-DD"):
            validate_birth_profile(profile(date="12-04-1995"), "bride")

    def test_birth_profile_rejects_invalid_time(self):
        with self.assertRaisesRegex(ValueError, "local birth time"):
            validate_birth_profile(profile(time="8:30 AM"), "groom")

    def test_birth_profile_rejects_unknown_iana_timezone(self):
        with self.assertRaisesRegex(ValueError, "valid installed IANA timezone"):
            validate_birth_profile(profile(timezone_id="Not/A_Real_Zone"), "bride")

    def test_birth_profile_accepts_valid_iana_timezone(self):
        result = validate_birth_profile(profile(timezone_id="Asia/Kolkata"), "bride")
        self.assertEqual(result["timezone_id"], "Asia/Kolkata")

    def test_all_eight_kootas_are_scored_and_total_is_bounded(self):
        result = calculate_ashtakoota(chart(10.0), chart(20.0))
        self.assertEqual(len(result["kootas"]), 8)
        self.assertEqual(result["maximum_points"], 36)
        self.assertEqual(sum(item["maximum"] for item in result["kootas"]), 36)
        self.assertGreaterEqual(result["total_points"], 0)
        self.assertLessEqual(result["total_points"], 36)
        self.assertEqual(result["total_points"], 33.0)

    def test_each_koota_is_reported_with_its_own_score(self):
        result = calculate_ashtakoota(chart(10.0), chart(20.0))
        points = {item["name"]: item["points"] for item in result["kootas"]}
        self.assertEqual(points, {
            "Varna": 1, "Vashya": 2, "Tara": 3.0, "Yoni": 2,
            "Graha Maitri": 5, "Gana": 5, "Bhakoot": 7, "Nadi": 8,
        })

    def test_yoni_enemy_pair_is_scored_zero(self):
        # Ashwini = Horse; Hasta = Buffalo (great-enemy pair in selected table).
        result = calculate_ashtakoota(chart(1.0), chart(165.0))
        yoni = next(item for item in result["kootas"] if item["name"] == "Yoni")
        self.assertEqual(yoni["points"], 0)

    def test_same_nadi_scores_zero(self):
        # Ashwini and Ardra are both Adi Nadi.
        result = calculate_ashtakoota(chart(1.0), chart(68.0))
        nadi = next(item for item in result["kootas"] if item["name"] == "Nadi")
        self.assertEqual(nadi["points"], 0)

    def test_accepts_calculate_chart_systems_wrapper(self):
        bride = {"systems": chart(10.0)}
        groom = {"systems": chart(20.0)}
        result = calculate_ashtakoota(bride, groom)
        self.assertEqual(result["maximum_points"], 36)

    def test_rejects_moon_sign_or_nakshatra_label_mismatch(self):
        invalid = chart(10.0)
        invalid["Vedic (Sidereal)"]["moon_sign"] = "Pisces"
        with self.assertRaisesRegex(ValueError, "Moon-sign label"):
            calculate_ashtakoota(invalid, chart(20.0))

    def test_same_nakshatra_is_janma_tara_and_scores_zero(self):
        result = calculate_ashtakoota(chart(1.0), chart(10.0))
        tara = next(item for item in result["kootas"] if item["name"] == "Tara")
        self.assertEqual(tara["points"], 0)
        self.assertFalse(tara["bride"]["favourable"])
        self.assertFalse(tara["groom"]["favourable"])

    def test_one_unfavourable_tara_direction_scores_half(self):
        # Ashwini to Krittika is count 3 (Vipat); reverse is count 26 (Mitra).
        result = calculate_ashtakoota(chart(1.0), chart(28.0))
        tara = next(item for item in result["kootas"] if item["name"] == "Tara")
        self.assertEqual(tara["points"], 1.5)
        self.assertFalse(tara["bride"]["favourable"])
        self.assertTrue(tara["groom"]["favourable"])

    def test_rejects_pada_that_disagrees_with_moon_longitude(self):
        invalid = chart(10.0)
        invalid["Vedic (Sidereal)"]["pada"] = 1
        with self.assertRaisesRegex(ValueError, "Nakshatra pada"):
            calculate_ashtakoota(invalid, chart(20.0))

    def test_rejects_unknown_ascendant_sign(self):
        invalid = chart(10.0)
        invalid["Vedic (Sidereal)"]["ascendant"] = "Unknown"
        with self.assertRaisesRegex(ValueError, "ascendant sign"):
            calculate_ashtakoota(invalid, chart(20.0))

    def test_rejects_non_mapping_systems_container(self):
        invalid = {"systems": ["not", "a", "mapping"]}
        with self.assertRaisesRegex(ValueError, "systems container"):
            calculate_ashtakoota(invalid, chart(20.0))

    def test_rejects_non_mapping_vedic_section(self):
        invalid = {"systems": {"Vedic (Sidereal)": ["not", "a", "mapping"]}}
        with self.assertRaisesRegex(ValueError, "Vedic sidereal section"):
            calculate_ashtakoota(invalid, chart(20.0))


if __name__ == "__main__":
    unittest.main()
