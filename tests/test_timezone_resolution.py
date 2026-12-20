import unittest
from datetime import timezone
from unittest.mock import patch

from core.places import local_to_utc, resolve_timezone_id


class HistoricalTimezoneTests(unittest.TestCase):
    def test_iana_timezone_applies_historical_offset(self):
        # Kolkata observed wartime DST; historical rules differ from today's +05:30.
        result = local_to_utc(
            "1900-01-01", "12:00:00", 22.5726, 88.3639,
            "Kolkata, India", timezone_id="Asia/Kolkata",
        )
        self.assertEqual(result.tzinfo, timezone.utc)
        self.assertEqual(result.isoformat(), "1900-01-01T06:38:50+00:00")

    def test_daylight_saving_ambiguous_time_requires_confirmation(self):
        with self.assertRaisesRegex(ValueError, "occurs twice"):
            local_to_utc(
                "2023-11-05", "01:30:00", 40.7128, -74.0060,
                "New York, USA", timezone_id="America/New_York",
            )

    def test_daylight_saving_fold_selects_the_confirmed_occurrence(self):
        earlier = local_to_utc(
            "2023-11-05", "01:30:00", 40.7128, -74.0060,
            "New York, USA", timezone_id="America/New_York", fold=0,
        )
        later = local_to_utc(
            "2023-11-05", "01:30:00", 40.7128, -74.0060,
            "New York, USA", timezone_id="America/New_York", fold=1,
        )
        self.assertEqual((later - earlier).total_seconds(), 3600)

    def test_nonexistent_daylight_saving_time_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            local_to_utc(
                "2023-03-12", "02:30:00", 40.7128, -74.0060,
                "New York, USA", timezone_id="America/New_York",
            )

    def test_invalid_coordinates_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "valid ranges"):
            resolve_timezone_id(95, 200, timezone_id="Asia/Kolkata")

    def test_invalid_timezone_name_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "IANA timezone"):
            resolve_timezone_id(22.57, 88.36, timezone_id="Not/A_Timezone")

    def test_manual_offset_is_only_used_when_explicitly_supplied(self):
        result = local_to_utc(
            "2024-01-01", "12:00", 22.57, 88.36, "Kolkata",
            utc_offset_hours=5.5,
        )
        self.assertEqual(result.isoformat(), "2024-01-01T06:30:00+00:00")


if __name__ == "__main__":
    unittest.main()
