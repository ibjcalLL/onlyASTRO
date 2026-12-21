import unittest

from core.special_comparative_report import build_special_comparative_report


class AstronomyComparativeReportTests(unittest.TestCase):
    def test_report_displays_measured_positions_and_backend_separately(self):
        chart = {
            "astronomy": {"backend": "Astronomy Engine"},
            "systems": {
                "Vedic (Sidereal)": {
                    "positions": {"Sun": 12.345678, "Moon": 210.5},
                },
            },
            "strength_rows": [],
        }
        report = build_special_comparative_report(chart, {}, {}, [], "en")
        self.assertIn("ASTRONOMY — MEASURED POSITION EVIDENCE", report)
        self.assertIn("Astronomy calculation backend: Astronomy Engine", report)
        self.assertIn("Sun: longitude 12.345678°; latitude 0.000000°", report)
        self.assertIn("not interpreted here as independent symbolic predictions", report)

    def test_report_does_not_invent_astronomy_positions_when_missing(self):
        report = build_special_comparative_report({}, {}, {}, [], "en")
        self.assertIn("ASTRONOMY — MEASURED POSITION EVIDENCE", report)
        self.assertIn("No measured planetary coordinate payload was supplied.", report)
        self.assertNotIn("Sun: longitude", report)


if __name__ == "__main__":
    unittest.main()
