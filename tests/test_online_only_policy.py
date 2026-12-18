import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class ConnectivityModePolicyTests(unittest.TestCase):
    def test_app_opens_without_a_network_gate(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("def on_start(self):", app)
        self.assertIn("Online mode is default; Offline mode is available.", app)
        self.assertNotIn("Clock.schedule_interval(self._refresh_connectivity, 3.0)", app)
        self.assertNotIn("if not self._require_internet():", app)
        self.assertIn('self.location_mode=Spinner(text="Online",values=("Online","Offline")', app)

    def test_offline_place_resolver_is_used_only_when_selected(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        places = (ROOT / "core" / "offline_places.py").read_text(encoding="utf-8")
        calculation = app.split("    def _calculate(self,data,lang,mode=", 1)[1].split("    def _error(self,message):", 1)[0]
        self.assertIn("offline_geocode(data.get", calculation)
        self.assertIn('data.get("location_mode", "Online") == "Offline"', calculation)
        self.assertIn("def offline_geocode(place):", places)
        self.assertIn('"kolkata":', places)
        self.assertIn("latitude ±90", places)
        self.assertIn("utc_offset_hours=utc_offset", calculation)

    def test_numerology_and_palmistry_do_not_need_place_lookup(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        calculation = app.split("    def _calculate(self,data,lang,mode=", 1)[1].split("    def _error(self,message):", 1)[0]
        self.assertIn('reading_type in ("Integrated reading", "Astrology")', calculation)
        self.assertIn('elif reading_type == "Numerology":', calculation)
        self.assertIn("build_numerology_report(numerology, code)", calculation)
        self.assertIn("build_palmistry_report(palm_inputs, code)", calculation)
        self.assertIn("astrology_required", calculation)

    def test_palm_photos_are_optional_and_below_birth_details(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("OPTIONAL PALM PHOTOGRAPHS", app)
        self.assertIn("palm_photo_card = self._make_card(form_card", app)
        self.assertIn("# Palm photographs are optional", app)
        self.assertNotIn("Please attach BOTH palm photographs", app)
        photo_block = app.split("# Palm photographs are optional references. Invalid optional files are skipped,", 1)[1].split('data["location_mode"]', 1)[0]
        self.assertIn("Skipped (optional)", photo_block)
        self.assertNotIn("return", photo_block)

    def test_trilingual_script_fonts_are_applied_per_script_run(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        fonts = (ROOT / "core" / "script_fonts.py").read_text(encoding="utf-8")
        workflow = (ROOT / ".github" / "workflows" / "android.yml").read_text(encoding="utf-8")
        self.assertIn("apply_script_fonts", app)
        self.assertIn("spec_body=Label(text=apply_script_fonts(spec_text),markup=True", app)
        self.assertIn("JyotiBengali", fonts)
        self.assertIn("JyotiDevanagari", fonts)
        self.assertIn("NotoSansBengali.ttf", workflow)
        self.assertIn("NotoSansDevanagari.ttf", workflow)
        self.assertIn("verify_unicode_fonts.py", workflow)

    def test_android_permissions_still_support_optional_online_lookup(self):
        spec = (ROOT / "buildozer.spec").read_text(encoding="utf-8")
        self.assertIn("android.permissions = INTERNET, ACCESS_NETWORK_STATE", spec)

    def test_history_and_report_copy_are_available_offline(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("def copy_report(self,*_):", app)
        self.assertIn("def show_history(self,*_):", app)
        self.assertNotIn("if not self._require_internet(): return", app)

    def test_report_history_is_not_persisted_to_disk(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("reports.json", source)
        self.assertNotIn("json.dump", source)
        self.assertNotIn("json.load", source)
        self.assertIn("self.report_history=[]", source)
        self.assertIn("self.report_history.insert", source)

    def test_user_supplied_values_are_escaped_before_kivy_markup(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn('replace("[", "&bl;").replace("]", "&br;")', source)
        self.assertIn("safe_markup(data['name'])", source)
        self.assertIn("safe_markup(place)", source)
        self.assertIn('safe_markup(r.get("name",""))', source)

    def test_dashamahavidya_watermark_is_added_to_dashboard_screens(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("def add_dashamahavidya_watermark(screen):", app)
        self.assertIn("add_dashamahavidya_watermark(home)", app)
        self.assertIn("add_dashamahavidya_watermark(report_screen)", app)
        self.assertIn("add_dashamahavidya_watermark(history_screen)", app)
        self.assertIn("add_dashamahavidya_watermark(screen)", app)

    def test_multilingual_mantra_welcome_and_dashboard_theme(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("ॐ गं गणपतये नमः", app)
        self.assertIn("ওঁ গং গণপতয়ে নমঃ", app)
        self.assertIn("Om Gam Ganapataye Namah", app)
        self.assertIn('self.outer_manager.current = "welcome"', app)
        self.assertIn('self.outer_manager.current = "dashboard"', app)

if __name__ == "__main__":
    unittest.main()
