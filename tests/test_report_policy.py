import unittest

from core.report_policy import missing_report_fields, required_report_fields

class ReportPolicyTests(unittest.TestCase):
    def test_overall_requires_all_birth_details(self):
        self.assertEqual(required_report_fields("Overall prediction", "Integrated reading"),
                         ("name", "date", "time", "place"))

    def test_numerology_does_not_require_birth_time_or_place(self):
        self.assertEqual(missing_report_fields({"name":"A", "date":"2000-01-01"},
                                               "Detailed report", "Numerology"), [])

    def test_palmistry_can_run_without_birth_details_or_photos(self):
        self.assertEqual(missing_report_fields({}, "Detailed report", "Palmistry"), [])

    def test_astrology_requires_birth_time_and_place(self):
        self.assertEqual(missing_report_fields({"name":"A", "date":"2000-01-01"},
                                               "Detailed report", "Astrology"),
                         ["Time of birth (HH:MM or HH:MM:SS)", "Place of birth"])

if __name__ == "__main__":
    unittest.main()
