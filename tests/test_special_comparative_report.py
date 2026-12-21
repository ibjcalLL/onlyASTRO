import unittest

from core.special_comparative_report import build_special_comparative_report


class SpecialComparativeReportTests(unittest.TestCase):
    def setUp(self):
        self.chart = {
            "systems": {
                "Vedic (Sidereal)": {"ascendant": "Aries", "moon_sign": "Taurus", "nakshatra": "Rohini"},
                "Western (Tropical)": {"sun_sign": "Leo", "moon_sign": "Gemini"},
                "KP-inspired": {"nakshatra_lord": "Moon", "sub_lord": "Venus", "note": "Simplified KP layer"},
                "Jaimini-inspired": {"chara_karakas": [{"role": "Atmakaraka", "planet": "Sun"}]},
                "Vimshottari Dasha": {"birth_mahadasha": "Moon", "balance_years": 4.2},
                "Vedic Navamsa (D9)": {"planetary_signs": {"Sun": "Cancer"}},
                "Western Planetary Aspects": {"aspects": [{"planet_a": "Sun", "planet_b": "Moon", "aspect": "trine"}]},
                "Parashari Graha Drishti": {"aspects": [{"planet": "Jupiter", "aspect_house": 5}]},
                "Planetary Dignity": {"placements": [{"planet": "Sun", "dignity": "exalted"}]},
                "Annual Profection": {"age_years": 30, "activated_house": 7},
                "Chinese Zodiac": {"animal": "Dragon", "element": "Wood"},
                "Numerology": {"life_path": 3},
            },
            "strength_rows": [{"planet": "Sun", "sign": "Leo", "house": 5, "score": 2},
                              {"planet": "Saturn", "sign": "Cancer", "house": 8, "score": -1}],
            "astronomy": {
                "backend": "test fixture",
                "positions": {"Sun": {"longitude_deg": 120.0, "latitude_deg": 0.0}},
            },
        }
        self.numerology = {
            "Pythagorean": {"life_path": 3, "expression": 5, "method": "Date/name"},
            "Chaldean": {"name_number": 6, "compound_name_total": 24, "method": "Letter groups"},
            "Pythagorean Extended": {"soul_urge": 2, "personal_year": 8, "method": "Cycles"},
            "Birth Weekday Numerology": {"weekday": "Monday", "weekday_lord": "Moon", "method": "Weekday"},
            "Indian Ank Jyotish (birth-number layer)": {"moolank": 2, "bhagyank": 3, "method": "Birth date"},
            "Chinese Lo Shu Grid": {"grid": {"1": 1, "2": 0}, "missing_numbers": [2], "method": "Grid"},
            "Hebrew Gematria (Latin proxy)": {"name_total": 12, "method": "Latin proxy"},
            "Greek Isopsephy (Latin proxy)": {"name_total": 15, "method": "Latin proxy"},
        }
        self.palms = {
            "left": {"hand_shape": "Earth", "head_line": "straight", "heart_line": "curved",
                     "life_line": "deep", "fate_line": "clear", "thumb": "firm", "fingers": "balanced"},
            "right": {"hand_shape": "Air", "head_line": "sloping", "heart_line": "straight",
                      "life_line": "curved", "fate_line": "faint", "thumb": "flexible", "fingers": "long"},
        }
        self.remedies = [{"planet": "Sun", "yantra": "Surya Yantra",
                          "mantra": ("ॐ सूर्याय नमः", "ওঁ সূর্যায় নমঃ",
                                     "Om Suryaya Namah", "ॐ सूर्याय नमः")}]

    def test_all_four_comparative_layers_and_four_script_mantra(self):
        report = build_special_comparative_report(
            self.chart, self.numerology, self.palms, self.remedies, "en"
        )
        for heading in (
            "ASTROLOGY — METHOD-BY-METHOD COMPARISON",
            "INTEGRATED ASTROLOGY SYNTHESIS",
            "NUMEROLOGY — METHOD-BY-METHOD COMPARISON",
            "INTEGRATED NUMEROLOGY SYNTHESIS",
            "PALMISTRY — METHOD-BY-METHOD COMPARISON",
            "INTEGRATED PALMISTRY SYNTHESIS",
            "ASTROLOGY + NUMEROLOGY + PALMISTRY — COMBINED COMPARISON",
            "FOUR-DOMAIN INTEGRATION — MEASURED ASTRONOMY + THREE INTERPRETIVE TRADITIONS",
            "ASTRONOMY — MEASURED POSITION EVIDENCE",
        ):
            self.assertIn(heading, report)
        for method in ("Vedic (Sidereal)", "Western (Tropical)", "KP-inspired",
                       "Jaimini-inspired", "Vimshottari Dasha", "Vedic Navamsa (D9)",
                       "Western Planetary Aspects", "Parashari Graha Drishti",
                       "Planetary Dignity", "Annual Profection", "Chinese Zodiac"):
            self.assertIn(method, report)
        for method in self.numerology:
            self.assertIn(method, report)
        for mantra in self.remedies[0]["mantra"]:
            self.assertIn(mantra, report)
        self.assertLess(report.index("Sanskrit:"), report.index("Bengali:"))
        self.assertLess(report.index("Bengali:"), report.index("English Roman transliteration:"))
        self.assertLess(report.index("English Roman transliteration:"), report.index("Hindi Script (Devanagari):"))

    def test_numerology_and_palmistry_guidance_are_included_without_invented_rituals(self):
        report = build_special_comparative_report(
            self.chart, self.numerology, self.palms, self.remedies, "en"
        )
        self.assertIn("NUMEROLOGY-LINKED DEVOTIONAL GUIDANCE", report)
        self.assertIn("PALM-OBSERVATION PRACTICAL GUIDANCE", report)
        self.assertIn("Traditional graha link: Jupiter", report)
        self.assertIn("No universal ritual remedy is assigned to palm features", report)

    def test_dated_dasha_timeline_is_summarized_not_dumped_into_table(self):
        self.chart["systems"]["Vimshottari Dasha"]["timeline"] = {
            "active_mahadasha": {
                "lord": "Saturn", "start_utc": "2020-01-01T00:00:00+00:00",
                "end_utc": "2039-01-01T00:00:00+00:00"
            },
            "active_antardasha": {
                "lord": "Mercury", "start_utc": "2024-01-01T00:00:00+00:00",
                "end_utc": "2027-01-01T00:00:00+00:00"
            },
        }
        report = build_special_comparative_report(
            self.chart, self.numerology, self.palms, self.remedies, "en"
        )
        self.assertIn("Current Vimshottari Mahadasha: Saturn", report)
        self.assertIn("Current Antardasha: Mercury", report)
        self.assertNotIn("antardashas:", report)

    def test_malformed_top_level_and_method_payloads_do_not_crash(self):
        report = build_special_comparative_report(
            None, {"Pythagorean": None}, {"left": None, "right": "bad"},
            "not-a-remedy-list", "en"
        )
        self.assertIn("UNIFIED SPECIAL COMPARATIVE RESULT", report)
        self.assertIn("Evidence coverage", report)
        self.assertIn("No usable input", report)

    def test_partial_inputs_do_not_crash(self):
        report = build_special_comparative_report(
            {}, {}, {"left": {}, "right": {}}, [], "bn"
        )
        self.assertIn("সমন্বিত বিশেষ তুলনামূলক", report)
        self.assertIn("মন্ত্র", report)
        self.assertIn("কোনো প্রতিকারের প্রস্তাব", report)


    def test_combined_synthesis_explicitly_distinguishes_four_evidence_domains(self):
        report = build_special_comparative_report(
            self.chart, self.numerology, self.palms, self.remedies, "en"
        )
        self.assertIn(
            "FOUR-DOMAIN INTEGRATION — MEASURED ASTRONOMY + THREE INTERPRETIVE TRADITIONS",
            report,
        )
        self.assertIn("ASTRONOMY — MEASURED POSITION EVIDENCE", report)
        self.assertIn("Astrology", report)
        self.assertIn("Numerology", report)
        self.assertIn("Palmistry", report)
        self.assertIn("measured coordinate evidence", report)
        self.assertNotIn("COMPLETE THREE-TRADITION INTEGRATION", report)

    def test_bengali_and_hindi_four_domain_synthesis_labels_are_present(self):
        bn = build_special_comparative_report({}, {}, {}, [], "bn")
        hi = build_special_comparative_report({}, {}, {}, [], "hi")
        self.assertIn("চার ক্ষেত্রের সমন্বয়", bn)
        self.assertIn("चार क्षेत्रों का एकीकरण", hi)



    def test_malformed_strength_scores_and_dasha_periods_are_skipped_safely(self):
        chart = {
            "systems": {"Vimshottari Dasha": {"timeline": {
                "active_mahadasha": {"lord": "Saturn", "start_utc": None},
                "active_antardasha": "malformed",
            }}},
            "strength_rows": [
                {"planet": "Saturn", "score": "high"},
                {"planet": "Mars", "score": True},
                {"planet": "Jupiter", "score": 2},
            ],
        }
        report = build_special_comparative_report(chart, {}, {}, [], "en")
        self.assertIsInstance(report, str)
        self.assertIn("Jupiter", report)
        self.assertNotIn("Current Antardasha", report)

    def test_non_finite_strength_scores_do_not_crash_or_leak_nan(self):
        chart = {"strength_rows": [{"planet": "Mars", "score": float("nan")}]}
        report = build_special_comparative_report(chart, {}, {}, [], "en")
        self.assertIsInstance(report, str)
        self.assertNotRegex(report.lower(), r"(?<![a-z])nan(?![a-z])")

    def test_report_starts_with_four_domain_coverage_snapshot(self):
        report = build_special_comparative_report(self.chart, self.numerology, self.palms, [], "en")
        heading = "REPORT EVIDENCE COVERAGE AT A GLANCE"
        self.assertIn(heading, report)
        self.assertLess(report.index(heading), report.index("ASTROLOGY — METHOD-BY-METHOD COMPARISON"))
        self.assertIn("Astronomy: available", report)

    def test_bengali_and_hindi_coverage_snapshot_is_localized(self):
        bn = build_special_comparative_report({}, {}, {}, [], "bn")
        hi = build_special_comparative_report({}, {}, {}, [], "hi")
        self.assertIn("প্রতিবেদনের প্রমাণের পরিধি এক নজরে", bn)
        self.assertIn("জ্যোতির্বিজ্ঞান: অনুপস্থিত", bn)
        self.assertIn("रिपोर्ट साक्ष्य कवरेज एक नज़र में", hi)
        self.assertIn("खगोल विज्ञान: अनुपलब्ध", hi)


if __name__ == "__main__":
    unittest.main()
