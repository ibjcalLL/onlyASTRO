import unittest

from core.localization import LANGUAGES, TEXT, normalize_language, t


class TrilingualLocalizationTests(unittest.TestCase):
    def test_exactly_three_supported_report_languages(self):
        self.assertEqual(LANGUAGES, {
            "en": "English",
            "bn": "বাংলা",
            "hi": "हिन्दी",
        })

    def test_language_names_and_codes_normalize(self):
        cases = {
            "English": "en", "en": "en",
            "বাংলা": "bn", "Bengali": "bn", "bn": "bn",
            "हिन्दी": "hi", "हिंदी": "hi", "Hindi": "hi", "hi": "hi",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(normalize_language(value), expected)

    def test_unknown_language_falls_back_to_english(self):
        self.assertEqual(normalize_language("French"), "en")
        self.assertEqual(t("French", "strong"), TEXT["en"]["strong"])

    def test_seven_system_heading_is_translated(self):
        self.assertEqual(t("en", "systems"), "Seven-system comparison")
        self.assertIn("সাত", t("bn", "systems"))
        self.assertIn("सात", t("hi", "systems"))

    def test_core_report_sections_exist_in_all_languages(self):
        required = ("strong", "weak", "problems", "systems", "remedies", "disclaimer")
        for lang in ("en", "bn", "hi"):
            for key in required:
                with self.subTest(language=lang, key=key):
                    self.assertTrue(t(lang, key).strip())


if __name__ == "__main__":
    unittest.main()
