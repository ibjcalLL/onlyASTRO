import unittest
from unittest.mock import patch

from core.places import resolve_birthplace


class OnlineLocationTests(unittest.TestCase):
    def test_online_lookup_returns_coordinates_and_place_label(self):
        with patch("core.places.search_birthplaces_online", return_value=(
            {"lat": 22.57, "lon": 88.36, "display_name": "Kolkata, India"},
        )):
            result = resolve_birthplace("Kolkata, India")
        self.assertEqual(result, (22.57, 88.36, "Kolkata, India"))

    def test_ambiguous_place_requires_user_selection(self):
        matches = (
            {"lat": 22.57, "lon": 88.36, "display_name": "Kolkata, India"},
            {"lat": 23.23, "lon": 87.08, "display_name": "Kolkata, Bangladesh"},
        )
        with patch("core.places.search_birthplaces_online", return_value=matches):
            with self.assertRaisesRegex(ValueError, "More than one place matches"):
                resolve_birthplace("Kolkata")

    def test_selected_candidate_bypasses_additional_geocoder_request(self):
        candidate = {"lat": 22.57, "lon": 88.36, "display_name": "Kolkata, India"}
        with patch("core.places.search_birthplaces_online") as lookup:
            result = resolve_birthplace("Kolkata, India", selected=candidate)
        lookup.assert_not_called()
        self.assertEqual(result, (22.57, 88.36, "Kolkata, India"))


    def test_selected_candidate_rejects_non_finite_coordinates(self):
        for lat, lon in ((float("nan"), 88.36), (22.57, float("inf")),
                         (float("-inf"), 88.36)):
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaisesRegex(ValueError, "invalid coordinates|outside valid ranges"):
                    resolve_birthplace(
                        "Kolkata, India",
                        selected={"display_name": "Kolkata, India", "lat": lat, "lon": lon},
                    )

    def test_online_failure_is_reported(self):
        with patch("core.places.search_birthplaces_online", side_effect=OSError("network unavailable")):
            with self.assertRaisesRegex(OSError, "network unavailable"):
                resolve_birthplace("Burdwan, India")

    def test_selected_birthplace_rejects_nan_and_infinite_coordinates(self):
        from core.places import resolve_birthplace
        for lat, lon in ((float("nan"), 10), (10, float("inf")), (float("-inf"), 10)):
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaisesRegex(ValueError, "outside valid ranges"):
                    resolve_birthplace("Selected Place", {"display_name": "Selected Place", "lat": lat, "lon": lon})


if __name__ == "__main__":
    unittest.main()
