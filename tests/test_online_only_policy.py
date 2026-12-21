import unittest
import inspect
from pathlib import Path

from core.places import resolve_birthplace

ROOT = Path(__file__).resolve().parents[1]


class OnlineLocationPolicyTests(unittest.TestCase):
    def test_app_uses_single_birthplace_lookup_path(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("location_mode", app)
        self.assertIn('data.get("place", ""), selected=data.get("birthplace_selection")', app)
        self.assertIn("Find and Select Birthplace Online", app)
        self.assertNotIn("current_location_btn", app)
        self.assertNotIn("reverse_geocode", app)

    def test_resolver_has_no_mode_switch_or_fallback_argument(self):
        self.assertEqual(tuple(inspect.signature(resolve_birthplace).parameters), ("place", "selected"))
        places = (ROOT / "core" / "places.py").read_text(encoding="utf-8")
        resolver = places.split("def resolve_birthplace(", 1)[1]
        self.assertIn("search_birthplaces_online(place, limit=8)", resolver)
        self.assertIn("More than one place matches", resolver)

    def test_birthplace_is_single_active_input_and_location_is_gps_only(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        places = (ROOT / "core" / "places.py").read_text(encoding="utf-8")
        spec = (ROOT / "buildozer.spec").read_text(encoding="utf-8")
        workflow = (ROOT / ".github" / "workflows" / "android.yml").read_text(encoding="utf-8")
        self.assertIn("Find and Select Birthplace Online", app)
        self.assertNotIn("ACCESS_FINE_LOCATION", app + spec + workflow)
        self.assertNotIn("ACCESS_COARSE_LOCATION", app + spec + workflow)
        self.assertNotIn("ACCESS_BACKGROUND_LOCATION", app + spec + workflow)
        self.assertNotIn("reverse_geocode", app + places)
        self.assertNotIn("current_location_btn", app)
        self.assertNotIn('birthplace_state', app)
        self.assertNotIn('birthplace_district', app)
        self.assertNotIn('list_indian_birthplace_states', places)
        self.assertNotIn('list_indian_birthplace_districts', places)
        # The approved birthplace selector is a flat searchable Census list,
        # not a State -> District cascade; online geocoding remains explicit.
        self.assertIn('def list_indian_birthplaces(query="", limit=100):', places)
        self.assertIn('ORDER BY place_name COLLATE NOCASE', places)
        self.assertIn('search_birthplaces_online(place, limit=8)', places)

    def test_report_scope_options_are_explicit_and_wired(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        workflow = (ROOT / "core" / "report_workflow.py").read_text(encoding="utf-8")
        for label in (
            "Overall Prediction", "Details Prediction", "Forecast Period Specific",
            "Astrology", "Numerology", "Palmistry", "Integrated Forecast Reading",
            "Comparative Integrated Prediction", "Traditional Remedies & Guidance",
        ):
            self.assertIn(label, app)
        for label in (
            "Yearly Prediction - Current Year", "Monthly Prediction - Current Year",
            "Advanced Forecast - Next 5 Years - Yearly Only",
            "Advanced Forecast - Next 5 Years (60 Months) - Monthly",
        ):
            self.assertIn(label, workflow)
        self.assertIn("resolve_generation_workflow", app)
        self.assertIn('action="kundali" if is_kundali_action else "report"', app)
        self.assertIn('data["forecast_period"] = workflow["forecast_period"]', app)
        self.assertIn('forecast_kind=data.get("forecast_period", "yearly")', app)

    def test_numerology_and_palmistry_do_not_need_place_lookup(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        calculation = app.split("    def _calculate(self,data,lang,mode=", 1)[1].split("    def _error(self,message):", 1)[0]
        self.assertIn('elif reading_type == "Numerology":', calculation)
        self.assertIn("build_numerology_report(numerology, code)", calculation)
        self.assertIn("build_palmistry_report(palm_inputs, code,", calculation)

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
