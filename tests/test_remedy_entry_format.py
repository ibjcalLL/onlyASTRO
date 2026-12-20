import unittest
from core.remedy_catalog import MANTRAS, YANTRAS
from core.remedy_entry_format import remedy_sections
class RemedyEntryFormatTests(unittest.TestCase):
    def test_section_order_is_consistent_for_both_catalogues(self):
        for entry in YANTRAS + MANTRAS:
            with self.subTest(name=entry["name"]):
                sections = remedy_sections(entry)
                self.assertEqual(tuple(label for label, _ in sections), ("PURPOSE", "TRADITIONAL USAGE", "PERFORMING / CHANTING PROCESS"))
                self.assertTrue(all(value for _, value in sections))
if __name__ == "__main__": unittest.main()
