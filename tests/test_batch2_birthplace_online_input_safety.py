import unittest
from unittest.mock import patch

from core.places import geocode


class BirthplaceOnlineInputSafetyTests(unittest.TestCase):
    def test_empty_query_is_rejected_without_network(self):
        with patch("core.places._online_lookup") as lookup:
            with self.assertRaises(ValueError):
                geocode("  ")
            lookup.assert_not_called()

    def test_overlong_query_is_rejected_without_network(self):
        with patch("core.places._online_lookup") as lookup:
            with self.assertRaises(ValueError):
                geocode("x" * 201)
            lookup.assert_not_called()

    def test_coordinate_pair_is_not_treated_as_a_place_name(self):
        with patch("core.places._online_lookup") as lookup:
            with self.assertRaisesRegex(ValueError, "coordinate pair"):
                geocode("22.5726, 88.3639")
            lookup.assert_not_called()

    def test_control_character_query_is_rejected_without_network(self):
        with patch("core.places._online_lookup") as lookup:
            with self.assertRaises(ValueError):
                geocode("Kolkata\x00India")
            lookup.assert_not_called()


if __name__ == "__main__":
    unittest.main()
