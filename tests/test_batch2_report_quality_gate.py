import unittest

from core.report_quality_gate import evaluate_report_quality


class ReportQualityGateTests(unittest.TestCase):
    def test_required_sections_are_reported_when_missing(self):
        result = evaluate_report_quality({"summary": "Ready"}, required_sections=("summary", "forecast"))
        self.assertFalse(result["ok"])
        self.assertEqual(result["content"]["missing"], ["forecast"])

    def test_empty_sections_are_reported(self):
        result = evaluate_report_quality({"summary": " ", "details": "Text"})
        self.assertEqual(result["content"]["empty"], ["summary"])

    def test_unexpected_control_character_fails_unicode_gate(self):
        result = evaluate_report_quality({"summary": "safe\x00text"})
        self.assertFalse(result["ok"])
        self.assertFalse(result["unicode"]["summary"]["ok"])

    def test_complete_provenance_is_accepted(self):
        provenance = {key: "verified" for key in
                      ("engine", "zodiac", "ayanamsa", "time_basis", "sampling", "limitations")}
        self.assertTrue(evaluate_report_quality({"summary": "Text"}, provenance=provenance)["provenance_ok"])

    def test_incomplete_provenance_fails(self):
        self.assertFalse(evaluate_report_quality({"summary": "Text"}, provenance={})["provenance_ok"])


if __name__ == "__main__":
    unittest.main()
