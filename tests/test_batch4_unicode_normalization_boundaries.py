import unittest
from core.unicode_text import normalize_unicode, decode_utf8, encode_utf8

class UnicodeNormalizationBoundaryTests(unittest.TestCase):
    def test_normalization_uses_nfc(self):
        self.assertEqual(normalize_unicode("e\u0301"),"é")
    def test_utf8_decoder_strips_bom_by_default(self):
        self.assertEqual(decode_utf8(b"\xef\xbb\xbfJyoti"),"Jyoti")
    def test_malformed_utf8_is_rejected(self):
        with self.assertRaises(UnicodeDecodeError): decode_utf8(b"\xff")
    def test_surrogate_is_rejected(self):
        with self.assertRaises(UnicodeEncodeError): normalize_unicode("\ud800")
    def test_utf8_encoder_has_no_bom_by_default(self):
        self.assertEqual(encode_utf8("Jyoti"),b"Jyoti")

if __name__=="__main__": unittest.main()
