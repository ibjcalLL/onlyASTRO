import unittest

from core.localization import LANGUAGES, TEXT, audit_translation_catalog, normalize_language, t


class TranslationCatalogAuditTests(unittest.TestCase):
    def test_supported_language_labels_and_catalogue_are_complete(self):
        audit = audit_translation_catalog()
        self.assertEqual(set(audit["languages_checked"]), {"en", "bn", "hi"})
        self.assertEqual(set(LANGUAGES), {"en", "bn", "hi"})
        self.assertTrue(audit["key_parity_complete"], audit["issues"])
        self.assertTrue(all(row["complete"] for row in audit["language_results"].values()))
        self.assertTrue(audit["human_translation_review_required"])

    def test_audit_reports_missing_empty_and_extra_keys(self):
        sample = {
            "en": {"title": "Title", "greeting": "Hello {name}"},
            "bn": {"title": "", "extra": "অতিরিক্ত", "greeting": "নমস্কার"},
        }
        audit = audit_translation_catalog(sample)
        self.assertFalse(audit["key_parity_complete"])
        self.assertEqual(audit["language_results"]["bn"]["missing_keys"], [])
        self.assertEqual(audit["language_results"]["bn"]["extra_keys"], ["extra"])
        self.assertEqual(audit["language_results"]["bn"]["empty_or_non_text_values"], ["title"])
        self.assertEqual(audit["language_results"]["bn"]["placeholder_mismatches"], ["greeting"])

    def test_catalogue_rejects_missing_english_baseline(self):
        with self.assertRaises(ValueError):
            audit_translation_catalog({"bn": {"title": "শিরোনাম"}})

    def test_language_aliases_resolve_consistently(self):
        self.assertEqual(normalize_language("বাংলা"), "bn")
        self.assertEqual(normalize_language("Bengali"), "bn")
        self.assertEqual(normalize_language("हिंदी"), "hi")
        self.assertEqual(normalize_language("unknown"), "en")
        self.assertEqual(t("bn", "strong"), TEXT["bn"]["strong"])


if __name__ == "__main__":
    unittest.main()
