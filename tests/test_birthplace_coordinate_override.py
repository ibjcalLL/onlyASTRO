import unittest

from core.places import validate_birthplace_coordinates


class BirthplaceCoordinateOverrideTests(unittest.TestCase):
    def test_valid_coordinate_pair_is_normalized(self):
        self.assertEqual(
            validate_birthplace_coordinates("22.5726", "88.3639"),
            (22.5726, 88.3639),
        )

    def test_boundary_coordinates_are_valid(self):
        self.assertEqual(validate_birthplace_coordinates(-90, -180), (-90.0, -180.0))
        self.assertEqual(validate_birthplace_coordinates(90, 180), (90.0, 180.0))

    def test_out_of_range_coordinates_are_rejected(self):
        for latitude, longitude in ((90.0001, 0), (-90.0001, 0), (0, 180.0001), (0, -180.0001)):
            with self.subTest(latitude=latitude, longitude=longitude):
                with self.assertRaisesRegex(ValueError, "Latitude must"):
                    validate_birthplace_coordinates(latitude, longitude)

    def test_non_numeric_and_boolean_coordinates_are_rejected(self):
        for latitude, longitude in (("north", "east"), (True, 88.0), (22.0, False)):
            with self.subTest(latitude=latitude, longitude=longitude):
                with self.assertRaises(ValueError):
                    validate_birthplace_coordinates(latitude, longitude)

    def test_non_finite_coordinates_are_rejected(self):
        for latitude, longitude in (("nan", 0), (0, "inf"), ("-inf", 1)):
            with self.subTest(latitude=latitude, longitude=longitude):
                with self.assertRaisesRegex(ValueError, "finite"):
                    validate_birthplace_coordinates(latitude, longitude)


if __name__ == "__main__":
    unittest.main()
