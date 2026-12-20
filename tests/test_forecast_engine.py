import unittest
from datetime import date
from core.forecast_engine import build_future_forecast, _personal_year

class FutureForecastTests(unittest.TestCase):
    def setUp(self):
        self.chart={"ascendant":100.0,"strength_rows":[
            {"planet":"Jupiter","sign":"Cancer","house":9,"score":2},
            {"planet":"Saturn","sign":"Aries","house":8,"score":-1}]}
        self.remedies=[{"planet":"Saturn","yantra":"Shani Yantra",
            "mantra":("ॐ शनैश्चराय नमः","ওঁ শনৈশ্চরায় নমঃ","Om Shanaishcharaya Namah","Salutation to Shani.")}]
    def test_five_years_and_60_months_are_generated(self):
        report=build_future_forecast(self.chart,"1990-01-01",{"Pythagorean":{"life_path":2}}, {}, self.remedies, start_year=2027, years=5)
        self.assertIn("Year 2027",report)
        self.assertIn("Year 2031",report)
        self.assertIn("January 2027",report)
        self.assertIn("December 2031",report)
        self.assertEqual(report.count("Personal month:"),60)
        self.assertIn("MAJOR SIDEREAL SIGN-INGRESS EVENTS", report)
        self.assertIn("Dasha context:", report)
        self.assertIn("Major transits:", report)
        self.assertIn("Career & job:", report)
        self.assertIn("Marriage & relationships:", report)
        self.assertNotIn("Career & job: Career & job", report)
        self.assertIn("PROSPERITY & PRACTICAL ACTION PLAN",report)
        self.assertIn("Simple practice:",report)
        self.assertIn("Mantra (Devanagari):",report)
    def test_all_languages_and_remedies(self):
        for lang, expected in (("en","STRONG POINTS"),("bn","শক্তিশালী দিক"),("hi","मजबूत पक्ष")):
            report=build_future_forecast(self.chart,date(1990,1,1),None,{},self.remedies,lang,start_year=2027,years=5)
            self.assertIn(expected,report)
            self.assertIn("Shani Yantra",report)
            self.assertIn({"en":"PROSPERITY & PRACTICAL ACTION PLAN","bn":"সমৃদ্ধি ও বাস্তব কর্মপরিকল্পনা","hi":"समृद्धि और व्यावहारिक कार्ययोजना"}[lang],report)
    def test_malformed_optional_domain_inputs_are_safely_omitted(self):
        chart = {"ascendant": 0, "strength_rows": [None, "bad"], "systems": []}
        result = build_future_forecast(
            chart, "1990-01-01", numerology=["bad"],
            palms={"left": None, "right": "bad"}, remedies="bad",
            start_year=2027, years=1, forecast_kind="yearly",
        )
        self.assertIn("Birth numerology input unavailable", result)
        self.assertIn("Palmistry:", result)

    def test_non_mapping_chart_is_rejected(self):
        with self.assertRaises(TypeError):
            build_future_forecast([], "1990-01-01", start_year=2027, years=1)

    def test_missing_palms_are_not_invented(self):
        report=build_future_forecast(self.chart,"1990-01-01",None,{},[])
        self.assertIn("no reliable",report.lower())
        self.assertIn("no remedy has been invented",report.lower())
    def test_jaimini_karaka_and_chara_dasha_context_is_included(self):
        self.chart["systems"] = {"Jaimini-inspired": {
            "chara_karakas_7": [
                {"karaka": "Atmakaraka", "planet": "Jupiter"},
                {"karaka": "Amatyakaraka", "planet": "Saturn"},
            ],
            "chara_dasha": {
                "direction": "forward",
                "periods": [{
                    "sign": "Aries", "duration_years": 7,
                    "period_start_year": 0, "period_end_year": 7,
                }],
                "timeline_note": "Relative offsets, not calendar dates.",
                "method_note": "One documented convention; lineage variants exist.",
            },
            "limitations": ["Interpretation varies by lineage."],
        }}
        report = build_future_forecast(
            self.chart, "1990-01-01", lang="en", start_year=2027, years=1
        )
        self.assertIn("JAIMINI KARAKA & CHARA DASHA CONTEXT", report)
        self.assertIn("Atmakaraka — Jupiter", report)
        self.assertIn("Aries: 7 years (offset 0–7)", report)
        self.assertIn("Relative offsets, not calendar dates.", report)
        self.assertIn("lineage variants exist", report)

    def test_jaimini_seven_and_eight_karaka_options_are_both_rendered(self):
        self.chart["systems"] = {"Jaimini-inspired": {
            "chara_karakas_7": [
                {"karaka": "Atmakaraka", "planet": "Jupiter"},
                {"karaka": "Darakaraka", "planet": "Moon"},
            ],
            "chara_karakas_8": [
                {"karaka": "Atmakaraka", "planet": "Rahu"},
                {"karaka": "PitruKaraka", "planet": "Jupiter"},
            ],
        }}
        report = build_future_forecast(
            self.chart, "1990-01-01", lang="en", start_year=2027, years=1
        )
        self.assertIn("Seven-karaka option:", report)
        self.assertIn("Atmakaraka — Jupiter", report)
        self.assertIn("Eight-karaka option (Rahu included):", report)
        self.assertIn("Atmakaraka — Rahu", report)
        self.assertIn("PitruKaraka — Jupiter", report)

    def test_jaimini_karaka_option_labels_are_localized(self):
        self.chart["systems"] = {"Jaimini-inspired": {
            "chara_karakas_7": [{"karaka": "Atmakaraka", "planet": "Sun"}],
            "chara_karakas_8": [{"karaka": "PitruKaraka", "planet": "Rahu"}],
        }}
        bn = build_future_forecast(
            self.chart, "1990-01-01", lang="bn", start_year=2027, years=1
        )
        hi = build_future_forecast(
            self.chart, "1990-01-01", lang="hi", start_year=2027, years=1
        )
        self.assertIn("সাত-কারক পদ্ধতি", bn)
        self.assertIn("আট-কারক পদ্ধতি (রাহু-সহ)", bn)
        self.assertIn("सात-कारक विकल्प", hi)
        self.assertIn("आठ-कारक विकल्प (राहु सहित)", hi)

    def test_jaimini_roles_planets_signs_and_direction_are_localized(self):
        self.chart["systems"] = {"Jaimini-inspired": {
            "chara_karakas_7": [{"karaka": "Atmakaraka", "planet": "Jupiter"}],
            "chara_dasha": {
                "direction": "forward",
                "periods": [{"sign": "Aries", "duration_years": 7,
                             "period_start_year": 0, "period_end_year": 7}],
                "timeline_note": "Relative offsets, not calendar dates.",
                "method_note": "One documented convention; lineage variants exist.",
            },
        }}
        bn = build_future_forecast(self.chart, "1990-01-01", lang="bn",
                                   start_year=2027, years=1, forecast_kind="yearly")
        hi = build_future_forecast(self.chart, "1990-01-01", lang="hi",
                                   start_year=2027, years=1, forecast_kind="yearly")
        self.assertIn("আত্মকারক — বৃহস্পতি", bn)
        self.assertIn("মেষ: 7 বছর", bn)
        self.assertIn("(সামনের দিকে)", bn)
        self.assertIn("आत्मकारक — बृहस्पति", hi)
        self.assertIn("मेष: 7 वर्ष", hi)
        self.assertIn("(आगे की दिशा)", hi)

    def test_jaimini_section_is_omitted_when_layer_is_unavailable(self):
        report = build_future_forecast(
            self.chart, "1990-01-01", lang="en", start_year=2027, years=1
        )
        self.assertNotIn("JAIMINI KARAKA & CHARA DASHA CONTEXT", report)

    def test_personal_year_is_stable(self):
        self.assertEqual(_personal_year(date(1990,1,1),2027),_personal_year(date(1990,1,1),2027))

    def test_forecast_window_rejects_invalid_year_counts_and_start_years(self):
        chart = {"ascendant": 0, "strength_rows": [], "systems": {}}
        for years in (0, 11):
            with self.assertRaises(ValueError):
                build_future_forecast(chart, "2000-01-01", years=years, start_year=2027)
        with self.assertRaises(TypeError):
            build_future_forecast(chart, "2000-01-01", years=True, start_year=2027)
        with self.assertRaises(ValueError):
            build_future_forecast(chart, "2000-01-01", years=5, start_year=9991)

if __name__=="__main__": unittest.main()
