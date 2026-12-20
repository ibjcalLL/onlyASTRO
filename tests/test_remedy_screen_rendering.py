"""UI wiring checks for the Remedy reference screens."""
import unittest
from pathlib import Path

SOURCE = (Path(__file__).resolve().parents[1] / "main.py").read_text(encoding="utf-8")


class RemedyScreenRenderingTests(unittest.TestCase):
    def test_mantra_catalog_uses_native_script_shaping_helper(self):
        self.assertIn("_welcome_script_widget(", SOURCE)
        self.assertIn('"remedy_" + str(index) + "_" + key', SOURCE)
        self.assertIn('font_name=font, halign="left"', SOURCE)

    def test_exhaustive_table_displays_actual_mantra_examples(self):
        self.assertIn('"MANTRA EXAMPLES & REFERENCE NOTES"', SOURCE)
        self.assertIn('entry["examples"]', SOURCE)
        self.assertIn('"REPRESENTATIVE MANTRAS\\n"', SOURCE)

    def test_all_yantra_catalogue_is_connected_to_the_button(self):
        self.assertIn('entries = MANTRAS if is_mantra else YANTRAS', SOURCE)
        self.assertIn('("All Yantras list"', SOURCE)


if __name__ == "__main__":
    unittest.main()
