import unittest

from core.indic_legacy_codec import (
    CodecProfile, UnsupportedIndicMappingError, decode_legacy, encode_legacy,
)


class IndicLegacyCodecBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.profile = CodecProfile("test-fixture", {0xA1: "ক", 0xA2: "খ"})

    def test_ascii_and_verified_mapping_round_trip(self):
        source = "ABC কখ"
        encoded = encode_legacy(source, self.profile)
        self.assertEqual(decode_legacy(encoded, self.profile), source)

    def test_unknown_byte_fails_closed_with_offset(self):
        with self.assertRaisesRegex(UnsupportedIndicMappingError, "offset 0"):
            decode_legacy(b"\\xA3", self.profile)

    def test_unknown_unicode_fails_closed_with_offset(self):
        with self.assertRaisesRegex(UnsupportedIndicMappingError, "offset 0"):
            encode_legacy("গ", self.profile)

    def test_non_injective_table_is_rejected(self):
        with self.assertRaises(ValueError):
            CodecProfile("bad", {0xA1: "ক", 0xA2: "ক"})

    def test_invalid_byte_and_ascii_override_are_rejected(self):
        for mapping in ({256: "ক"}, {0x41: "ক"}):
            with self.assertRaises(ValueError):
                CodecProfile("bad", mapping)

    def test_non_nfc_mapping_value_is_rejected(self):
        with self.assertRaises(ValueError):
            CodecProfile("bad", {0xA1: "क़"})

    def test_decode_rejects_cross_byte_unicode_composition(self):
        profile = CodecProfile("composition-test", {0xA1: "क", 0xA2: "़"})
        with self.assertRaisesRegex(UnsupportedIndicMappingError, "non-NFC"):
            decode_legacy(b"\\xA1\\xA2", profile)


if __name__ == "__main__":
    unittest.main()
