import unittest
from core.remedy_catalog import MANTRAS
from core.remedy_script_presentation import MANTRA_SCRIPT_ORDER, ordered_mantra_presentations

class RemedyScriptPresentationTests(unittest.TestCase):
    def test_required_script_order_is_sanskrit_bengali_roman(self):
        self.assertEqual(tuple(key for _, key in MANTRA_SCRIPT_ORDER), ("sanskrit", "bengali", "roman"))

    def test_all_catalogue_entries_supply_ordered_presentations(self):
        for entry in MANTRAS:
            with self.subTest(name=entry["name"]):
                values = ordered_mantra_presentations(entry)
                self.assertEqual(len(values), 3)
                self.assertTrue(all(isinstance(value, str) and value.strip() for _, value in values))

if __name__ == "__main__":
    unittest.main()
