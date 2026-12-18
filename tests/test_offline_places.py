import unittest

from core.offline_places import offline_geocode
from core.places import local_to_utc
from datetime import datetime, timezone

class OfflinePlaceTests(unittest.TestCase):
    def test_indian_city_lookup_with_qualifiers(self):
        lat, lon, label, offset = offline_geocode("Kolkata, West Bengal, India")
        self.assertAlmostEqual(lat, 22.5726, places=3)
        self.assertAlmostEqual(lon, 88.3639, places=3)
        self.assertIn("Kolkata", label)
        self.assertEqual(offset, 5.5)

    def test_alias_and_international_city(self):
        self.assertEqual(offline_geocode("Bangalore")[2], "Bengaluru, Karnataka, India")
        self.assertEqual(offline_geocode("Kathmandu")[3], 5.75)

    def test_coordinate_lookup_and_bounds(self):
        lat, lon, label, offset = offline_geocode("22.5726, 88.3639")
        self.assertAlmostEqual(lat, 22.5726)
        self.assertAlmostEqual(lon, 88.3639)
        self.assertIn("Offline coordinates", label)
        self.assertEqual(offset, 6.0)
        with self.assertRaises(ValueError):
            offline_geocode("100, 200")

    def test_explicit_utc_offset_for_manual_coordinates(self):
        lat, lon, _label, offset = offline_geocode("22.5726, 88.3639, 5.5")
        self.assertAlmostEqual(lat, 22.5726)
        self.assertAlmostEqual(lon, 88.3639)
        self.assertEqual(offset, 5.5)

    def test_unknown_city_has_actionable_error(self):
        with self.assertRaisesRegex(ValueError, "not in the offline city list"):
            offline_geocode("Unknownville")

    def test_fixed_offset_utc_conversion(self):
        result = local_to_utc("2000-01-01", "12:00:00", 22.57, 88.36,
                              "Kolkata", utc_offset_hours=5.5)
        self.assertEqual(result, datetime(2000, 1, 1, 6, 30, tzinfo=timezone.utc))

if __name__ == "__main__":
    unittest.main()
