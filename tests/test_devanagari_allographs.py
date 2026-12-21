import unittest

from core.devanagari_allographs import analyse_devanagari_sequences


class DevanagariAllographDiagnosticsTests(unittest.TestCase):
    def test_reph_pattern(self):
        item, = analyse_devanagari_sequences("र्क")
        self.assertEqual(item.kind, "reph")

    def test_rakar_pattern(self):
        item, = analyse_devanagari_sequences("क्र")
        self.assertEqual(item.kind, "rakar")

    def test_nukta_pattern(self):
        item, = analyse_devanagari_sequences("क़")
        self.assertEqual(item.kind, "nukta")

    def test_vedic_mark_pattern(self):
        item, = analyse_devanagari_sequences("ॐ᳐")
        self.assertEqual(item.kind, "vedic_mark")

    def test_plain_text_has_no_special_sequence(self):
        self.assertEqual(analyse_devanagari_sequences("हिन्दी"), tuple())


if __name__ == "__main__":
    unittest.main()
