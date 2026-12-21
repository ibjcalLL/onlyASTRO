import unittest

from core.indic_legacy_codec import (
    CodecProfile, UnsupportedIndicMappingError, decode_legacy, encode_legacy,
)


class IndicLegacyCodecBoundaryTests(unittest.TestCase):
    def setUp(self):
        self.profile = CodecProfile("test-fixture", {0xA1: "ক", 0xA2: "খ"})

    def test_ascii_and_verified_mapping_round_trip(self):
        source = "ABC বাংলা"
        encoded = encode_legacy(source, self.profile)
        self.assertEqual(decode_legacy(encoded, self.profile), source)

    def test_unknown_byte_fails_closed_with_offset(self):
        with self.assertRaisesRegex(UnsupportedIndicMappingError, "offset 0"):
            decode_legacy(b"\xA3", self.profile)

    def test_unknown_unicode_fails_closed_with_offset(self):
        with self.assertRaisesRegex(UnsupportedIndicMappingError, "offset 0"):
            encode_legacy("গ", self.profile)

    def test_non_injective_table_is_rejected(self):
        with self.assertRaises(ValueError):
            CodecProfile("bad", {0xA1: "ক", 0xA2: "ক"})

    def test_invalid_mapping_byte_is_rejected(self):
        with self.assertRaises(ValueError):
            CodecProfile("bad", {256: "ক"})


if __name__ == "__main__":
    unittest.main()
