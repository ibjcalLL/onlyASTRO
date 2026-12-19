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

    def test_online_lookup_falls_back_and_offline_can_be_selected(self):
        places = (ROOT / "core" / "places.py").read_text(encoding="utf-8")
        offline = (ROOT / "core" / "offline_places.py").read_text(encoding="utf-8")
        self.assertIn("def resolve_birthplace(place, mode=\"Online\"):", places)
        self.assertIn('if mode == "Offline":', places)
        self.assertIn("lat, lon, label = geocode(place)", places)
        self.assertIn("lat, lon, label, offset = offline_geocode(place)", places)
        self.assertIn("except Exception as online_error:", places)
        self.assertIn("def offline_geocode(place):", offline)
        self.assertIn('"kolkata":', offline)
        self.assertIn("latitude ±90", offline)
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        calculation = app.split("    def _calculate(self,data,lang,mode=", 1)[1].split("    def _error(self,message):", 1)[0]
        self.assertIn("resolve_birthplace(", calculation)
        self.assertIn('data.get("location_mode", "Online")', calculation)
        self.assertIn("utc_offset_hours=utc_offset", calculation)

    def test_numerology_and_palmistry_do_not_need_place_lookup(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        calculation = app.split("    def _calculate(self,data,lang,mode=", 1)[1].split("    def _error(self,message):", 1)[0]
        self.assertIn('reading_type in ("Integrated reading", "Astrology", "Comparative Integrated Predictions")', calculation)
        self.assertIn('elif reading_type == "Numerology":', calculation)
        self.assertIn("build_numerology_report(numerology, code)", calculation)
        self.assertIn("build_palmistry_report(palm_inputs, code)", calculation)
        self.assertIn("astrology_required", calculation)

    def test_palm_photos_are_optional_and_below_birth_details(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("OPTIONAL PALM PHOTOGRAPHS • BOTH HANDS", app)
        self.assertIn("Add palm photographs (optional)", app)
        self.assertIn("palm_photo_card = self._make_card(form_card", app)
        self.assertIn("palm_photo_card.height = dp(288)", app)
        self.assertIn("self.palm_photo_card.disabled = not active", app)
        self.assertIn("Palm photos are enabled: select valid LEFT and RIGHT images", app)
        validation = app.split("# Palm photos are optional; if enabled, require both left and right images.", 1)[1].split('data["location_mode"]', 1)[0]
        self.assertIn('for hand in (("left", "right") if self.palm_photo_enabled else ()):', validation)
        self.assertIn("os.path.isfile(photo_path)", validation)
        self.assertIn("20 * 1024 * 1024", validation)
        self.assertIn("return", validation)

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

    def test_normal_text_view_is_default_and_xml_pdf_are_optional(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("Normal Text View", app)
        self.assertIn("XML (advanced)", app)
        self.assertIn("PDF (optional)", app)
        self.assertIn('self.export_report("pdf")', app)
        self.assertIn('self.export_report("xml")', app)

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
