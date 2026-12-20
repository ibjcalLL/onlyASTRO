import unittest

from core.places import local_to_utc, resolve_birthplace, resolve_timezone_id


class BirthplaceTimezoneAuditTests(unittest.TestCase):
    def test_timezone_resolver_rejects_boolean_and_nonfinite_coordinates(self):
        for lat, lon in ((True, 88.0), (22.0, False), (float("nan"), 88.0),
                         (22.0, float("inf"))):
            with self.subTest(lat=lat, lon=lon):
                with self.assertRaises(ValueError):
                    resolve_timezone_id(lat, lon, "Asia/Kolkata")

    def test_selected_birthplace_rejects_boolean_coordinates(self):
        candidate = {"display_name": "Kolkata, India", "lat": True, "lon": 88.3639}
        with self.assertRaisesRegex(ValueError, "not booleans"):
            resolve_birthplace("Kolkata, India", selected=candidate)

    def test_selected_birthplace_requires_named_exact_selection(self):
        with self.assertRaisesRegex(ValueError, "named birthplace"):
            resolve_birthplace("", selected={"display_name": "", "lat": 0, "lon": 0})

    def test_local_time_rejects_nontext_and_boolean_dst_or_offset_inputs(self):
        with self.assertRaisesRegex(ValueError, "must be text"):
            local_to_utc(None, "12:00", 22.5, 88.3, "Kolkata", timezone_id="Asia/Kolkata")
        with self.assertRaisesRegex(ValueError, "DST fold"):
            local_to_utc("2020-01-01", "12:00", 22.5, 88.3, "Kolkata",
                         timezone_id="Asia/Kolkata", fold=True)
        with self.assertRaisesRegex(ValueError, "UTC offset"):
            local_to_utc("2020-01-01", "12:00", 22.5, 88.3, "Kolkata",
                         utc_offset_hours=True)


if __name__ == "__main__":
    unittest.main()
