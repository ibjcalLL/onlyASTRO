import unittest
from core.unified_reading import build_unified_section, calculate_report_inputs


class UnifiedReadingTests(unittest.TestCase):
    def setUp(self):
        self.chart = {
            "strength_rows": [
                {"planet": "Jupiter", "sign": "Cancer", "house": 9, "score": 2},
                {"planet": "Saturn", "sign": "Aries", "house": 8, "score": -1},
            ]
        }
        self.remedies = [{
            "planet": "Saturn", "yantra": "Shani Yantra",
            "mantra": ("ॐ शनैश्चराय नमः", "ওঁ শনৈশ্চরায় নমঃ",
                       "Om Shanaishcharaya Namah", "Salutation to Shani.")
        }]

    def test_malformed_top_level_inputs_render_safe_partial_report(self):
        text = build_unified_section(None, ["bad"], {"left": None}, "not-a-list")
        self.assertIn("COMPARATIVE COMBINED INTEGRATED ANALYSIS", text)
        self.assertIn("no usable input", text.lower())
        self.assertIn("No remedy was selected by the available calculation", text)

    def test_missing_palms_are_disclosed_not_invented(self):
        numerology, palms = calculate_report_inputs("Ada Lovelace", "1990-01-01")
        text = build_unified_section(self.chart, numerology, palms, self.remedies)
        self.assertIn("Palmistry is incomplete", text)
        self.assertIn("Partial report:", text)
        self.assertIn("Shani Yantra", text)
        self.assertIn("Om Shanaishcharaya Namah", text)

    def test_integrated_section_headings_are_localized(self):
        numerology, palms = calculate_report_inputs("বাংলা নাম", "1990-01-01")
        bn = build_unified_section(self.chart, numerology, palms, [], "bn")
        hi = build_unified_section(self.chart, numerology, palms, [], "hi")
        self.assertIn("সমন্বিত তুলনামূলক বিশ্লেষণ", bn)
        self.assertIn("প্রমাণের পরিধি", bn)
        self.assertIn("तुलनात्मक संयुक्त एकीकृत विश्लेषण", hi)
        self.assertIn("साक्ष्य कवरेज", hi)

    def test_native_script_name_does_not_break_report(self):
        numerology, palms = calculate_report_inputs("বাংলা নাম", "1990-01-01")
        self.assertIsNotNone(numerology)
        text = build_unified_section(self.chart, numerology, palms, self.remedies, "bn")
        self.assertIn("হস্তরেখার তথ্য অসম্পূর্ণ", text)

    def test_localized_hindi_section(self):
        numerology, palms = calculate_report_inputs("Ada Lovelace", "1990-01-01")
        text = build_unified_section(self.chart, numerology, palms, self.remedies, "hi")
        self.assertIn("तीनों प्रणालियों का संयुक्त आकलन", text)
        self.assertIn("यंत्र और मंत्र मार्गदर्शन", text)

    def test_bilateral_observations_are_passed_into_report(self):
        left = {"hand_shape": "Earth", "life_line": "deep"}
        right = {"hand_shape": "Air", "heart_line": "curved"}
        numerology, palms = calculate_report_inputs("Ada Lovelace", "1990-01-01", left, right)
        self.assertEqual(palms["left"]["hand_shape"], "Earth")
        self.assertEqual(palms["right"]["hand_shape"], "Air")
        text = build_unified_section(self.chart, numerology, palms, self.remedies)
        self.assertIn("Left hand: hand shape: Earth; life line: deep", text)
        self.assertIn("Right hand: hand shape: Air; heart line: curved", text)
        self.assertIn("Both hands contain user-entered observations", text)

    def test_unobserved_hand_shape_is_valid_for_skip(self):
        numerology, palms = calculate_report_inputs(
            "Ada Lovelace", "1990-01-01",
            {"hand_shape": "not_observed"}, {}
        )
        text = build_unified_section(self.chart, numerology, palms, self.remedies)
        self.assertIn("Palmistry is incomplete", text)




    def test_numerology_adds_only_transparent_number_association(self):
        from core.unified_reading import build_cross_system_remedies
        numerology = {
            "Pythagorean": {"life_path": 8},
            "Indian Ank Jyotish (birth-number layer)": {"moolank": 8, "bhagyank": 8},
        }
        candidates = [
            {"planet": "Saturn", "yantra": "Shani Yantra"},
            {"planet": "Jupiter", "yantra": "Guru Yantra"},
        ]
        result = build_cross_system_remedies(numerology, {}, candidates)
        self.assertTrue(result[0]["numerology_association"])
        self.assertEqual(result[0]["planet"], "Saturn")
        self.assertFalse(result[1]["numerology_association"])

    def test_native_script_birth_values_are_reported(self):
        numerology, palms = calculate_report_inputs("বাংলা নাম", "2000-01-01")
        text = build_unified_section(self.chart, numerology, palms, self.remedies, "bn")
        self.assertIn("life path=4", text)
        self.assertIn("Native Bengali numerology", text)
        self.assertIn("encoded number", text)
        self.assertNotIn("Latin proxy only", text)


class IntegratedComparisonTests(unittest.TestCase):
    def test_shared_themes_require_two_distinct_domains(self):
        from core.integrated_engine import build_integrated_comparison
        chart = {"strength_rows":[{"planet":"Mercury","sign":"Gemini","house":3,"score":2}]}
        numerology = {"Pythagorean":{"life_path":5}}
        palms = {"left":{"head_line":"straight"}, "right":{}}
        result = build_integrated_comparison(chart, numerology, palms)
        shared = {item["theme"]: item["domains"] for item in result["shared_themes"]}
        self.assertIn("communication", shared)
        self.assertEqual(set(shared["communication"]), {"Astrology", "Numerology"})
        # A palm observation can add a third-domain vote, but duplicate methods
        # in one domain can never inflate the agreement count.
        self.assertEqual(result["available_domains"], 3)

    def test_malformed_domain_payloads_are_ignored_without_crashing(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {"strength_rows": [None, "bad", {"planet": "Mercury", "score": "high"}],
             "systems": ["invalid"]},
            {"Pythagorean": None, "Chinese Lo Shu Grid": {"grid": ["bad"]}},
            {"left": None, "right": {"head_line": ["not", "a", "mapped", "value"]}},
        )
        self.assertEqual(result["available_domains"], 0)
        self.assertEqual(result["shared_themes"], [])

    def test_domain_coverage_exposes_evidence_and_theme_counts(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {"strength_rows": [{"planet": "Mercury", "score": 2}]},
            {"Pythagorean": {"life_path": 5}},
            {"left": {"head_line": "straight"}, "right": {}},
        )
        self.assertEqual(result["domain_coverage"]["Astrology"]["status"], "available")
        self.assertGreater(result["domain_coverage"]["Astrology"]["evidence_count"], 0)
        self.assertGreater(result["domain_coverage"]["Numerology"]["theme_count"], 0)
        self.assertEqual(result["domain_coverage"]["Palmistry"]["available"], True)

    def test_native_script_encoded_numbers_contribute_to_numerology_domain(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {},
            {"Native Bengali numerology": {"encoded_number": 5}},
            {},
        )
        self.assertTrue(result["domains"]["Numerology"]["available"])
        self.assertIn(
            "Native Bengali numerology encoded_number=5",
            result["domains"]["Numerology"]["evidence"],
        )
        self.assertEqual(result["available_domains"], 1)

    def test_boolean_values_are_not_accepted_as_numerology_numbers(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {}, {"Pythagorean": {"life_path": True}}, {}
        )
        self.assertFalse(result["domains"]["Numerology"]["available"])

    def test_missing_domains_are_not_treated_as_negative(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison({}, None, {})
        self.assertEqual(result["available_domains"], 0)
        self.assertEqual(result["shared_themes"], [])
        self.assertIn("0/4", result["coverage"])
        self.assertIn("0/3 interpretive traditions", result["tradition_coverage"])

    def test_report_contains_auditable_integrated_section(self):
        from core.unified_reading import build_unified_section
        chart = {"strength_rows":[{"planet":"Mercury","sign":"Gemini","house":3,"score":2}]}
        numerology = {"Pythagorean":{"life_path":5}}
        palms = {"left":{"hand_shape":"Air"}, "right":{"hand_shape":"Air"}}
        report = build_unified_section(chart, numerology, palms, [])
        self.assertIn("COMPARATIVE COMBINED INTEGRATED ANALYSIS", report)
        self.assertIn("Evidence coverage: 3/4", report)
        self.assertIn("Astronomy: no usable input", report)
        self.assertIn("Astrology:", report)
        self.assertIn("Numerology:", report)
        self.assertIn("Palmistry:", report)
        self.assertIn("communication", report)
        self.assertIn("not probabilities", report)


    def test_each_domain_casts_only_one_vote_per_theme(self):
        from core.integrated_engine import build_integrated_comparison
        chart = {"strength_rows":[
            {"planet":"Mercury","sign":"Gemini","house":3,"score":2},
            {"planet":"Jupiter","sign":"Cancer","house":9,"score":2},
        ]}
        numerology = {
            "Pythagorean":{"life_path":5,"expression":5},
            "Chaldean":{"name_number":5},
            "Indian Ank Jyotish (birth-number layer)":{"moolank":5,"bhagyank":5},
        }
        palms = {"left":{"hand_shape":"Air","head_line":"long"}, "right":{}}
        result = build_integrated_comparison(chart, numerology, palms)
        communication = next(x for x in result["shared_themes"] if x["theme"] == "communication")
        self.assertEqual(communication["agreement_count"], 3)
        self.assertEqual(set(communication["domains"]), {"Astrology","Numerology","Palmistry"})


    def test_lo_shu_rejects_boolean_counts_and_out_of_range_digits(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {}, {"Chinese Lo Shu Grid": {"grid": {"1": True, "5": 2, "10": 3, "0": 4, "8": False}}}, {}
        )
        self.assertTrue(result["domains"]["Numerology"]["available"])
        self.assertEqual(result["domains"]["Numerology"]["evidence"], ["Chinese Lo Shu present digits: 5"])
        self.assertEqual(result["available_domains"], 1)

    def test_bilateral_palm_observations_are_one_domain_vote(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {}, {"Pythagorean": {"life_path": 5}},
            {"left": {"hand_shape": "Air", "head_line": "straight"}, "right": {"hand_shape": "Air", "head_line": "long"}},
        )
        palm = result["domains"]["Palmistry"]
        self.assertTrue(palm["available"])
        self.assertEqual(len(palm["evidence"]), 2)
        self.assertEqual(result["available_domains"], 2)
        communication = next(x for x in result["shared_themes"] if x["theme"] == "communication")
        self.assertEqual(communication["agreement_count"], 2)
        self.assertEqual(set(communication["domains"]), {"Numerology", "Palmistry"})


    def test_integrated_evidence_labels_and_rules_are_localized(self):
        from core.unified_reading import build_unified_section
        chart = {"strength_rows": [{"planet": "Mercury", "score": 2}]}
        numerology = {"Pythagorean": {"life_path": 5}}
        palms = {"left": {"head_line": "straight"}, "right": {}}
        en = build_unified_section(chart, numerology, palms, [], "en")
        bn = build_unified_section(chart, numerology, palms, [], "bn")
        hi = build_unified_section(chart, numerology, palms, [], "hi")
        self.assertIn("Astronomy: no usable input", en)
        self.assertIn("खगोल विज्ञान: उपयोगी इनपुट उपलब्ध नहीं", hi)
        self.assertIn("জ্যোতির্বিজ্ঞান: ব্যবহারযোগ্য তথ্য নেই", bn)
        self.assertIn("अंतर-परंपरा सहमति", hi)
        self.assertIn("আন্তঃপদ্ধতিগত মিল", bn)
        self.assertNotIn("no usable input", bn)
        self.assertNotIn("no usable input", hi)


    def test_cross_domain_tension_is_auditable_without_calling_it_contradiction(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {"strength_rows": [{"planet": "Saturn", "score": 2}]}, {},
            {"left": {"fate_line": "faint"}, "right": {}},
        )
        tension = next(item for item in result["tensions"] if set(item["themes"]) == {"discipline", "flexibility"})
        self.assertEqual(tension["domains"]["discipline"], ["Astrology"])
        self.assertEqual(tension["domains"]["flexibility"], ["Palmistry"])
        self.assertIn("not a logical contradiction", tension["note"])

    def test_duplicate_numerology_methods_do_not_inflate_theme_agreement(self):
        from core.integrated_engine import build_integrated_comparison
        result = build_integrated_comparison(
            {},
            {"Pythagorean": {"life_path": 5, "expression": 5}, "Chaldean": {"name_number": 5}, "Native Bengali numerology": {"encoded_number": 5}},
            {},
        )
        communication = next(item for item in result["single_domain_themes"] if item["theme"] == "communication")
        self.assertEqual(communication["domains"], ["Numerology"])
        self.assertTrue(result["domains"]["Numerology"]["available"])
        self.assertEqual(result["available_domains"], 1)
