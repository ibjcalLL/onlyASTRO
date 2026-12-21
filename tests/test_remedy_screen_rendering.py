"""UI wiring checks for the Remedy reference screens."""
import unittest
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


class RemedyScreenRenderingTests(unittest.TestCase):
    def test_mantra_catalog_uses_native_script_shaping_helper_for_four_requested_forms(self):
        self.assertIn("_welcome_script_widget(", SOURCE)
        self.assertIn('"remedy_" + str(index) + "_" + key', SOURCE)
        self.assertIn('("SANSKRIT (DEVANAGARI)", "sanskrit", "JyotiSanskrit")', SOURCE)
        self.assertIn('("বাংলা (BENGALI SCRIPT TRANSCRIPTION)", mantra_bengali, "bengali", "JyotiBengali")', SOURCE)
        self.assertIn('("हिन्दी (DEVANAGARI TRANSCRIPTION)", mantra_hindi, "hindi_script", "JyotiDevanagari")', SOURCE)
        self.assertIn('("ENGLISH ROMAN TRANSLITERATION", entry["roman"], "roman", "JyotiLatin")', SOURCE)
        self.assertIn('font_name=font, halign="left"', SOURCE)

    def test_exhaustive_table_displays_actual_mantra_examples(self):
        self.assertIn('"MANTRA EXAMPLES & REFERENCE NOTES"', SOURCE)
        self.assertIn('entry["examples"]', SOURCE)
        self.assertIn('"REPRESENTATIVE MANTRAS\\n"', SOURCE)

    def test_all_yantra_catalogue_is_connected_to_the_button(self):
        self.assertIn('entries = MANTRAS if is_mantra else YANTRAS', SOURCE)
        self.assertIn('("All Yantras list"', SOURCE)
        self.assertIn('class YantraDiagram(Widget):', SOURCE)
        self.assertIn('diagram = YANTRA_DIAGRAMS.get(entry["name"])', SOURCE)
        self.assertIn('Stylised educational schematic', SOURCE)

    def test_remedy_dashboard_has_only_two_primary_catalogue_buttons(self):
        dashboard = SOURCE.split("def _build_remedy_dashboard", 1)[1].split("def _open_remedy_catalog", 1)[0]
        self.assertIn('("All Yantras list"', dashboard)
        self.assertIn('("All Mantras list"', dashboard)
        self.assertNotIn('("Exhaustive all Types of Mantras"', dashboard)
        self.assertIn('View 3×4 Mantra Classification Table', SOURCE)


if __name__ == "__main__":
    unittest.main()
