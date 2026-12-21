import unittest

from core.bengali_allographs import analyse_bengali_sequences


class BengaliAllographDiagnosticsTests(unittest.TestCase):
    def test_reph_pattern(self):
        item, = analyse_bengali_sequences("র্ক")
        self.assertEqual(item.kind, "reph")

    def test_ra_phala_pattern(self):
        item, = analyse_bengali_sequences("ক্র")
        self.assertEqual(item.kind, "ra_phala")

    def test_ya_phala_pattern(self):
        item, = analyse_bengali_sequences("ক্য")
        self.assertEqual(item.kind, "ya_phala")

    def test_preserves_source_and_reports_offsets(self):
        text = "বাংলা র্ক"
        items = analyse_bengali_sequences(text)
        self.assertEqual(text[items[0].start:items[0].end], items[0].text)

    def test_no_false_positive_for_plain_text(self):
        self.assertEqual(analyse_bengali_sequences("বাংলা ভাষা"), tuple())


if __name__ == "__main__":
    unittest.main()
