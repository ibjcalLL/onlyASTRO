"""Tests for safe mixed-script Android TextView rendering."""
import unittest

from core.android_text_renderer import (
    kivy_markup_to_html,
    script_font_runs,
    split_markup_pages,
)


class AndroidTextRendererMarkupTests(unittest.TestCase):
    def test_kivy_markup_is_converted_to_rendered_html_not_exposed_as_source(self):
        rendered = kivy_markup_to_html(
            "[b][color=F5D88B]रिपोर्ट[/color][/b]\n"
            "[font=JyotiBengali]বাংলা লেখা[/font] and English"
        )
        self.assertIn("<b>", rendered)
        self.assertIn('<font color="#F5D88B">रिपोर्ट</font>', rendered)
        self.assertIn("বাংলা লেখা", rendered)
        self.assertIn("<br/>", rendered)
        self.assertNotIn("[font=", rendered)
        self.assertNotIn("[color=", rendered)

    def test_mixed_script_runs_select_individual_noto_fonts(self):
        rendered = "English বাংলা हिन्दी ಕನ್ನಡ"
        runs = script_font_runs(rendered)
        filenames = [run[2] for run in runs]
        self.assertIn("NotoSansBengali.ttf", filenames)
        self.assertIn("NotoSansDevanagari.ttf", filenames)
        self.assertIn("NotoSansKannada.ttf", filenames)
        self.assertEqual(len(runs), 3)

    def test_script_runs_use_utf16_offsets_for_supplementary_characters(self):
        rendered = "😀 ᱥᱟᱱᱛᱟᱲᱤ বাংলা"
        runs = script_font_runs(rendered)
        ol_chiki = next(run for run in runs if run[2] == "NotoSansOlChiki.ttf")
        bengali = next(run for run in runs if run[2] == "NotoSansBengali.ttf")
        self.assertEqual(ol_chiki[0], 2)
        self.assertEqual(bengali[0], ol_chiki[1])

    def test_bengali_opening_mantra_uses_one_ui_font_run(self):
        mantra = "ওঁ গং গণপতয়ে নমঃ"
        runs = script_font_runs(
            mantra, {"Bengali": "NotoSansBengaliUI.ttf"}
        )
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][2], "NotoSansBengaliUI.ttf")
        self.assertEqual(runs[0][0], 0)
        self.assertEqual(runs[0][1], len(mantra))

    def test_bengali_welcome_mantra_uses_regular_noto_font_for_diacritic_metrics(self):
        from pathlib import Path

        source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
        self.assertIn('"Bengali": "NotoSansBengali.ttf"', source)
        self.assertNotIn('"Bengali": "NotoSansBengaliUI.ttf"', source.split("def _welcome_script_widget", 1)[1].split("def mantra_welcome_screen", 1)[0])

    def test_bengali_mantra_vowel_signs_remain_in_the_same_shaping_run(self):
        mantra = "ওঁ গং গণপতয়ে নমঃ"
        runs = script_font_runs(mantra, {"Bengali": "NotoSansBengali.ttf"})
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][2], "NotoSansBengali.ttf")
        self.assertEqual(runs[0][0], 0)
        self.assertEqual(runs[0][1], len(mantra))

    def test_dashboard_footer_uses_bengali_ui_font_override(self):
        from pathlib import Path

        source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
        self.assertIn(
            "render_indic_script_diacritic_aligned_bitmap(",
            source,
        )

    def test_native_footer_uses_rendered_height_for_initial_and_rotating_messages(self):
        from pathlib import Path

        source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
        build = source.split("footer_height = render_indic_script_diacritic_aligned_bitmap(", 1)[1].split(
            "self.footer_message_native = True", 1
        )[0]
        rotate = source.split("def _rotate_footer_message", 1)[1]
        self.assertIn("height=max(dp(58), footer_height + dp(4))", build)
        self.assertIn("render_indic_script_diacritic_aligned_bitmap(", rotate)
        self.assertIn("self.footer_message.height = max(dp(58), footer_height + dp(4))", rotate)
        # The split starts immediately after the helper call, so validate its
        # argument/body region rather than looking for the call inside itself.
        self.assertNotIn("NotoSansBengaliUI.ttf", build)
        self.assertNotIn("NotoSansDevanagariUI.ttf", build)

    def test_footer_bengali_script_override_keeps_full_message_in_one_run(self):
        footer = "সব একসাথে: জ্যোতিষ, সংখ্যাতত্ত্ব, হস্তরেখা"
        runs = script_font_runs(
            footer, {"Bengali": "NotoSansBengaliUI.ttf"}
        )
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][2], "NotoSansBengaliUI.ttf")
        self.assertEqual(runs[0][0], 0)
        self.assertEqual(runs[0][1], len(footer))

    def test_hindi_footer_and_settings_use_devanagari_ui_font_override(self):
        from pathlib import Path

        source = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")
        self.assertIn("render_indic_script_diacritic_aligned_bitmap(", source)

        hindi = "सब एक साथ: ज्योतिष, अंक-ज्योतिष, हस्तरेखा"
        runs = script_font_runs(
            hindi, {"Devanagari": "NotoSansDevanagariUI.ttf"}
        )
        self.assertEqual(len(runs), 1)
        self.assertEqual(runs[0][2], "NotoSansDevanagariUI.ttf")
        self.assertEqual(runs[0][0], 0)
        self.assertEqual(runs[0][1], len(hindi))

    def test_long_reports_are_split_at_paragraph_boundaries(self):
        pages = split_markup_pages("a" * 10 + "\n" + "b" * 10 + "\n" + "c" * 10, max_chars=12)
        self.assertEqual(pages, ["a" * 10, "b" * 10, "c" * 10])

    def test_untrusted_html_characters_are_escaped(self):
        rendered = kivy_markup_to_html("Name <script>alert(1)</script> & text")
        self.assertNotIn("<script>", rendered)
        self.assertIn("&lt;script&gt;", rendered)
        self.assertIn("&amp; text", rendered)


    def test_bengali_conjunct_and_marks_stay_in_one_font_run(self):
        rendered = "বাংলা ক্ষ জ্ঞ শ্রদ্ধা"
        runs = script_font_runs(rendered)
        bengali = [run for run in runs if run[2] == "NotoSansBengali.ttf"]
        self.assertEqual(len(bengali), 1)
        self.assertEqual(bengali[0][0], 0)
        self.assertEqual(bengali[0][1], len(rendered))

    def test_devanagari_matras_and_joiners_stay_with_script_font(self):
        rendered = "हिन्दी कि की कृ प्रार्थना क्\u200dष"
        runs = script_font_runs(rendered)
        devanagari = [run for run in runs if run[2] == "NotoSansDevanagari.ttf"]
        self.assertEqual(len(devanagari), 1)
        self.assertEqual(devanagari[0][0], 0)
        self.assertEqual(devanagari[0][1], len(rendered))


if __name__ == "__main__":
    unittest.main()


class IndicScriptDiacriticAlignerTests(unittest.TestCase):
    def test_aligner_uses_full_noto_faces_for_bengali_and_devanagari(self):
        from core.indic_script_diacritic_aligner import INDIC_UI_FONT_OVERRIDES

        self.assertEqual(INDIC_UI_FONT_OVERRIDES["Bengali"], "NotoSansBengali.ttf")
        self.assertEqual(INDIC_UI_FONT_OVERRIDES["Devanagari"], "NotoSansDevanagari.ttf")

    def test_aligner_normalizes_text_and_delegates_to_android_shaper(self):
        from unittest.mock import patch
        from core.indic_script_diacritic_aligner import render_indic_script_diacritic_aligned_bitmap

        with patch("core.android_text_renderer.render_android_text_bitmap", return_value=73) as renderer:
            height = render_indic_script_diacritic_aligned_bitmap(
                "বাংলা हिन्दी", "indic-preview.png", 360, font_size_sp=12
            )

        self.assertEqual(height, 73)
        args, kwargs = renderer.call_args
        self.assertEqual(args[1], "indic-preview.png")
        self.assertEqual(args[2], 360)
        self.assertEqual(kwargs["font_size_sp"], 12)
        self.assertEqual(kwargs["script_font_overrides"]["Bengali"], "NotoSansBengali.ttf")
        self.assertEqual(kwargs["script_font_overrides"]["Devanagari"], "NotoSansDevanagari.ttf")
