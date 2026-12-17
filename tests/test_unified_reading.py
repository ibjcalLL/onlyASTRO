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

    def test_missing_palms_are_disclosed_not_invented(self):
        numerology, palms = calculate_report_inputs("Ada Lovelace", "1990-01-01")
        text = build_unified_section(self.chart, numerology, palms, self.remedies)
        self.assertIn("Palmistry is pending", text)
        self.assertIn("not a completed three-system conclusion", text)
        self.assertIn("Shani Yantra", text)
        self.assertIn("Om Shanaishcharaya Namah", text)

    def test_native_script_name_does_not_break_report(self):
        numerology, palms = calculate_report_inputs("বাংলা নাম", "1990-01-01")
        self.assertIsNone(numerology)
        text = build_unified_section(self.chart, numerology, palms, self.remedies, "bn")
        self.assertIn("হস্তরেখা বিশ্লেষণ অপেক্ষমাণ", text)

    def test_localized_hindi_section(self):
        numerology, palms = calculate_report_inputs("Ada Lovelace", "1990-01-01")
        text = build_unified_section(self.chart, numerology, palms, self.remedies, "hi")
        self.assertIn("तीनों प्रणालियों का संयुक्त आकलन", text)
        self.assertIn("यंत्र और मंत्र उपाय", text)



