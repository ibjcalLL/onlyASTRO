import unittest

from core.unicode_text import decode_utf8, encode_utf8, normalize_unicode
from core.indic_alignment import grapheme_clusters


class IndicMalformedBoundaryTests(unittest.TestCase):
    def test_utf8_round_trip_for_bengali_and_devanagari(self):
        text = "বাংলা ক্ষ हिन्दी क्ष"
        self.assertEqual(decode_utf8(encode_utf8(text)), normalize_unicode(text))

    def test_invalid_utf8_is_rejected(self):
        for raw in (b"\x80", b"\xc0\xaf", b"\xed\xa0\x80", b"\xf5\x80\x80\x80"):
            with self.assertRaises(UnicodeDecodeError):
                decode_utf8(raw)

    def test_isolated_surrogate_is_rejected(self):
        with self.assertRaises(UnicodeEncodeError):
            normalize_unicode("\ud800")

    def test_cluster_offsets_are_contiguous_and_reconstruct_source(self):
        text = "ক্ষि ক्\u200dषि"
        clusters = grapheme_clusters(text)
        self.assertEqual("".join(item.text for item in clusters), text)
        self.assertEqual(clusters[0].start, 0)
        for left, right in zip(clusters, clusters[1:]):
            self.assertEqual(left.end, right.start)
        self.assertEqual(clusters[-1].end, len(text))


if __name__ == "__main__":
    unittest.main()
