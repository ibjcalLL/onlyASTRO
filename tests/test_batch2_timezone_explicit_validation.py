import unittest
from core.places import resolve_timezone_id

class ExplicitTimezoneValidationTests(unittest.TestCase):
    def test_explicit_iana_timezone_is_preserved(self):
        self.assertEqual(resolve_timezone_id(22.5726,88.3639,timezone_id="Asia/Kolkata"),"Asia/Kolkata")
    def test_invalid_timezone_is_rejected(self):
        with self.assertRaisesRegex(ValueError,"IANA timezone"):
            resolve_timezone_id(22.5726,88.3639,timezone_id="Not/AZone")
    def test_invalid_coordinates_are_rejected_with_explicit_zone(self):
        with self.assertRaises(ValueError):
            resolve_timezone_id(91,181,timezone_id="Asia/Kolkata")
    def test_boolean_coordinate_is_rejected(self):
        with self.assertRaises(ValueError):
            resolve_timezone_id(True,88.3639,timezone_id="Asia/Kolkata")

if __name__ == "__main__": unittest.main()
