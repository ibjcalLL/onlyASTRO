import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class OnlineOnlyPolicyTests(unittest.TestCase):
    def test_app_has_no_offline_selector_or_copy(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn('values=("Online","Offline")', app)
        self.assertIn('data["location_mode"] = "Online"', app)
        self.assertIn("Online birthplace lookup is enabled.", app)
        self.assertNotIn("Online mode is default; Offline mode is available.", app)

    def test_birthplace_resolution_never_falls_back_offline(self):
        places = (ROOT / "core" / "places.py").read_text(encoding="utf-8")
        resolver = places.split("def resolve_birthplace(", 1)[1]
        self.assertIn('lat, lon, label = geocode(place)', resolver)
        self.assertNotIn("offline_geocode", resolver)
        self.assertNotIn("automatic fallback", resolver)

    def test_report_scope_options_are_explicit_and_wired(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        for label in (
            "Overall Prediction", "Details Report",
            "Yearly Predictions - current year",
            "Monthly Prediction - current year",
            "Advanced Forecast - Next 5 year Prediction",
        ):
            self.assertIn(label, app)
        self.assertIn('detailed_scope = selected_scope == "Details Report"', app)
        self.assertIn('data["forecast_years"] = 5 if selected_scope == "Advanced Forecast - Next 5 year Prediction" else 1', app)
        self.assertIn('self.forecast_period.text = "Monthly"', app)

    def test_numerology_and_palmistry_do_not_need_place_lookup(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        calculation = app.split("    def _calculate(self,data,lang,mode=", 1)[1].split("    def _error(self,message):", 1)[0]
        self.assertIn('elif reading_type == "Numerology":', calculation)
        self.assertIn("build_numerology_report(numerology, code)", calculation)
        self.assertIn("build_palmistry_report(palm_inputs, code)", calculation)

    def test_settings_and_footer_use_native_android_text(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        renderer = (ROOT / "core" / "android_text_renderer.py").read_text(encoding="utf-8")
        registry = (ROOT / "core" / "indic_languages.py").read_text(encoding="utf-8")
        self.assertIn("render_android_text_bitmap", app)
        self.assertIn("font_for_text", renderer)
        self.assertIn('"Bengali": "NotoSansBengali.ttf"', registry)
        self.assertIn('"Devanagari": "NotoSansDevanagari.ttf"', registry)


if __name__ == "__main__":
    unittest.main()
