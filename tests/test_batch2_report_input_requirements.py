import unittest

from core.report_policy import missing_report_fields, required_report_fields


class ReportInputRequirementTests(unittest.TestCase):
    def test_numerology_requires_name_and_date_only(self):
        self.assertEqual(required_report_fields("Detailed report", "Numerology"), ("name", "date"))
        self.assertEqual(missing_report_fields({}, "Detailed report", "Numerology"),
                         ["Name", "Date of birth (YYYY-MM-DD)"])

    def test_palmistry_does_not_require_birth_details(self):
        self.assertEqual(required_report_fields("Detailed report", "Palmistry"), ())
        self.assertEqual(missing_report_fields({}, "Detailed report", "Palmistry"), [])

    def test_astrology_requires_all_birth_details(self):
        self.assertEqual(required_report_fields("Detailed report", "Astrology"),
                         ("name", "date", "time", "place"))

    def test_overall_prediction_requires_all_birth_details_even_for_numerology(self):
        self.assertEqual(required_report_fields("Overall prediction", "Numerology"),
                         ("name", "date", "time", "place"))

    def test_whitespace_only_values_are_missing(self):
        data = {"name": " ", "date": "2000-01-01", "time": "12:00", "place": "Kolkata"}
        self.assertEqual(missing_report_fields(data, "Overall prediction", "Astrology"), ["Name"])


if __name__ == "__main__":
    unittest.main()
