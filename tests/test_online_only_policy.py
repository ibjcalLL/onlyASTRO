import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class OnlineOnlyPolicyTests(unittest.TestCase):
    def test_app_requires_validated_internet_for_entire_runtime(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        connectivity = (ROOT / "core" / "connectivity.py").read_text(encoding="utf-8")
        spec = (ROOT / "buildozer.spec").read_text(encoding="utf-8")
        self.assertIn("def on_start(self):", app)
        self.assertIn("Clock.schedule_interval(self._refresh_connectivity, 3.0)", app)
        self.assertIn("def on_resume(self):", app)
        self.assertIn("def _require_internet(self):", app)
        self.assertIn("if not self._require_internet():", app)
        self.assertIn("NET_CAPABILITY_VALIDATED", connectivity)
        self.assertIn("NET_CAPABILITY_INTERNET", connectivity)
        self.assertIn("ACCESS_NETWORK_STATE", spec)
        self.assertIn("def _android_internet_validated", connectivity)
        self.assertIn("def _desktop_internet_reachable", connectivity)
        self.assertIn("NET_CAPABILITY_INTERNET = 12", connectivity)
        self.assertIn("NET_CAPABILITY_VALIDATED = 16", connectivity)
        self.assertIn("threading.Thread(target=check, daemon=True).start()", app)

    def test_runtime_connectivity_fails_closed(self):
        from unittest.mock import patch
        from core import connectivity
        with patch.object(connectivity.sys, "platform", "android"):
            with patch.object(connectivity, "_android_internet_validated", return_value=True):
                self.assertTrue(connectivity.internet_is_available())

        # Android Python builds may report sys.platform == "linux". Detect the
        # Android runtime marker and fall back to a real HTTPS reachability test.
        with patch.object(connectivity.sys, "platform", "linux"):
            with patch.dict("os.environ", {"ANDROID_ARGUMENT": "/data/data/org.jyotisangam"}):
                with patch.object(connectivity, "_android_internet_validated", side_effect=RuntimeError("Java bridge unavailable")):
                    with patch.object(connectivity, "_https_probe", return_value={"reachable": True, "status": 204, "error": ""}):
                        self.assertTrue(connectivity.internet_is_available())

        # Keep the online-only gate closed when neither Android validation nor
        # the external HTTPS probe can verify internet access.
        with patch.object(connectivity.sys, "platform", "linux"):
            with patch.dict("os.environ", {"ANDROID_ARGUMENT": "/data/data/org.jyotisangam"}):
                with patch.object(connectivity, "_android_internet_validated", return_value=False):
                    with patch.object(connectivity, "_https_probe", return_value={"reachable": False, "status": None, "error": "test offline"}):
                        self.assertFalse(connectivity.internet_is_available())

    def test_offline_mode_is_not_exposed_as_a_localized_feature(self):
        localization = (ROOT / "core" / "localization.py").read_text(encoding="utf-8")
        security = (ROOT / "SECURITY.md").read_text(encoding="utf-8")
        self.assertNotIn('"offline":', localization)
        self.assertIn("INTERNET and ACCESS_NETWORK_STATE", security)

    def test_connection_gate_reopens_if_dismissed_and_monitor_is_nonblocking(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("popup.is_open", app)
        self.assertIn("self._connection_popup_open = False", app)
        self.assertIn("on_open=lambda *_: setattr(self, \"_connection_popup_open\", True)", app)
        self.assertIn("on_dismiss=lambda *_: setattr(self, \"_connection_popup_open\", False)", app)
        self.assertIn("getattr(self, \"_connection_popup_open\", False)", app)
        self.assertIn("threading.Thread(target=check, daemon=True).start()", app)
        self.assertIn("Clock.schedule_once(", app)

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

    def test_online_only_is_the_single_permanent_application_mode(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        places = (ROOT / "core" / "places.py").read_text(encoding="utf-8")
        policy = (ROOT / "ONLINE_ONLY_MODE.md").read_text(encoding="utf-8").lower()

        # Prevent reintroduction of runtime mode switches and alternate resolvers.
        forbidden_identifiers = (
            "offline_mode", "hybrid_mode", "cache_first",
            "cached_geocode", "offline_geocode", "manual_coordinate_mode",
        )
        for identifier in forbidden_identifiers:
            self.assertNotIn(identifier, app.lower())
            self.assertNotIn(identifier, places.lower())

        self.assertIn("httpsconnection", places.lower())
        self.assertIn("nominatim.openstreetmap.org", places)
        self.assertIn("return _online_lookup(query)", places)
        self.assertIn("there is no saved-place cache", policy)
        # Assert the policy meaning, not a brittle exact sentence that changes
        # when the wording is clarified (for example, "permanent supported").
        self.assertIn("one permanent supported operating mode", policy)
        self.assertIn("**online-only**", policy)
        self.assertIn("internet connection is required", app.lower())

    def test_report_generation_always_resolves_place_online_first(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        start = source.index("    def _calculate(self,data,lang,mode=")
        end = source.index("    def _error(self,message):", start)
        calculation = source[start:end]
        self.assertIn('lat,lon,place_label=geocode(data["place"])', calculation)
        self.assertLess(
            calculation.index('geocode(data["place"])'),
            calculation.index("calculate_chart("),
        )
        self.assertIn("if not self._internet_available():", calculation)
        self.assertIn('if mode == "Overall prediction":', calculation)
        self.assertIn('elif reading_type == "Integrated reading":', calculation)


    def test_dashamahavidya_watermark_is_added_to_every_dashboard_screen(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("def add_dashamahavidya_watermark(screen):", app)
        self.assertIn("group.add(Color(.88, .70, .39, .075))", app)
        self.assertIn("Line(circle=(cx, cy, radius)", app)
        self.assertIn("add_dashamahavidya_watermark(home)", app)
        self.assertIn("add_dashamahavidya_watermark(report_screen)", app)
        self.assertIn("add_dashamahavidya_watermark(history_screen)", app)
        self.assertIn("add_dashamahavidya_watermark(screen)", app)
        self.assertIn("yantra-inspired", app)
    def test_multilingual_mantra_welcome_and_dashboard_theme(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        workflow = (ROOT / ".github" / "workflows" / "android.yml").read_text(encoding="utf-8")
        self.assertIn("ॐ गं गणपतये नमः", app)
        self.assertIn("ওঁ গং গণপতয়ে নমঃ", app)
        self.assertIn("Om Gam Ganapataye Namah", app)
        self.assertIn("Clock.schedule_once(lambda dt: self._enter_dashboard(), 3.8)", app)
        self.assertIn('self.outer_manager.current = "welcome"', app)
        self.assertIn('self.outer_manager.current = "dashboard"', app)
        self.assertIn("NotoSansBengali.ttf", workflow)
        self.assertIn("NotoSansDevanagari.ttf", workflow)
        self.assertIn('"background": (.035, .025, .12, 1)', app)
        self.assertIn('"gold": (.88, .70, .39, 1)', app)

if __name__ == "__main__":
    unittest.main()


    def test_diagnostics_preserve_android_and_https_failure_reasons(self):
        from unittest.mock import patch
        from core import connectivity
        with patch.object(connectivity, "_is_android_runtime", return_value=True):
            with patch.object(connectivity, "_android_internet_validated", side_effect=RuntimeError("bridge missing")):
                with patch.object(connectivity, "_https_probe", return_value={
                    "reachable": False, "status": None, "error": "DNS: test failure"
                }):
                    result = connectivity.internet_diagnostics()
        self.assertFalse(result["connected"])
        self.assertEqual(result["android_validation"], "check failed")
        self.assertIn("bridge missing", result["android_error"])
        self.assertIn("DNS", result["https_error"])

    def test_android_validated_network_does_not_depend_on_google_probe(self):
        from unittest.mock import patch
        from core import connectivity
        with patch.object(connectivity, "_is_android_runtime", return_value=True):
            with patch.object(connectivity, "_android_internet_validated", return_value=True):
                with patch.object(connectivity, "_https_probe") as probe:
                    result = connectivity.internet_diagnostics()
        self.assertTrue(result["connected"])
        probe.assert_not_called()


class MultilingualScriptRenderingTests(unittest.TestCase):
    def test_bengali_and_hindi_fonts_are_used_in_selector_and_reports(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn("class ScriptSpinnerOption(SpinnerOption)", app)
        self.assertIn('kwargs["font_name"] = "JyotiBengali"', app)
        self.assertIn('kwargs["font_name"] = "JyotiDevanagari"', app)
        self.assertIn('self.lang.bind(text=self._update_language_spinner_font)', app)
        self.assertIn('[font=JyotiBengali]', app)
        self.assertIn('[font=JyotiDevanagari]', app)

    def test_user_selected_language_is_applied_to_report_sections(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn('code = lang if lang in ("en", "bn", "hi") else "en"', app)
        self.assertIn("localized_report = self.format_report(", app)
        self.assertIn("build_unified_section(chart, numerology, palm_inputs, remedy_list, code)", app)
        self.assertIn("build_overall_prediction(chart, numerology, palm_inputs, remedy_list, code)", app)
        self.assertIn('if code == "bn":', app)
        self.assertIn('elif code == "hi":', app)
        self.assertIn("[font=JyotiBengali]", app)
        self.assertIn("[font=JyotiDevanagari]", app)


class MobileLayoutAndReportFlowTests(unittest.TestCase):
    def test_home_form_uses_responsive_single_column_on_phone(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn('compact_layout = Window.width < dp(520)', app)
        self.assertIn('cols=1 if compact_layout else 2', app)
        self.assertIn('form_card.bind(minimum_height=form_card.setter("height"))', app)

    def test_report_is_not_blocked_by_ui_thread_network_probe(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        method = app.split("    def _show_report(", 1)[1].split("    def format_report(", 1)[0]
        self.assertNotIn("_require_internet()", method)
        self.assertIn("self.screen_manager.current=\"report\"", method)
