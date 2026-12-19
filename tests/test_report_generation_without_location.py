import unittest

from core.report_modes import build_numerology_report, build_palmistry_report
from core.special_comparative_report import build_special_comparative_report
from core.unified_reading import calculate_report_inputs

class OptionalReportWithoutBirthplaceTests(unittest.TestCase):
    def test_numerology_report_builds_without_place_or_time(self):
        numerology, palms = calculate_report_inputs("Test User", "2000-01-01", {}, {})
        self.assertIsNotNone(numerology)
        report = build_numerology_report(numerology, "en")
        self.assertIn("DETAILED NUMEROLOGY REPORT", report)
        combined = build_special_comparative_report({}, numerology, palms, [], "en")
        self.assertIn("NUMEROLOGY", combined)

    def test_palmistry_report_builds_without_birth_details_or_photos(self):
        numerology, palms = calculate_report_inputs("", "", {}, {})
        report = build_palmistry_report(palms, "en")
        self.assertIn("DETAILED PALMISTRY REPORT", report)
        combined = build_special_comparative_report({}, numerology, palms, [], "en")
        self.assertIn("PALMISTRY", combined)

if __name__ == "__main__":
    unittest.main()
