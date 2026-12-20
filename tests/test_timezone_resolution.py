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

    def test_kathmandu_1986_forward_jump_rejects_nonexistent_local_time(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            local_to_utc(
                "1986-01-01", "00:05:00", 27.7172, 85.3240,
                "Kathmandu, Nepal", timezone_id="Asia/Kathmandu",
            )

    def test_lord_howe_half_hour_fold_requires_explicit_occurrence(self):
        with self.assertRaisesRegex(ValueError, "occurs twice"):
            local_to_utc(
                "2023-04-02", "01:45:00", -31.55, 159.08,
                "Lord Howe Island, Australia", timezone_id="Australia/Lord_Howe",
            )
        earlier = local_to_utc(
            "2023-04-02", "01:45:00", -31.55, 159.08,
            "Lord Howe Island, Australia", timezone_id="Australia/Lord_Howe", fold=0,
        )
        later = local_to_utc(
            "2023-04-02", "01:45:00", -31.55, 159.08,
            "Lord Howe Island, Australia", timezone_id="Australia/Lord_Howe", fold=1,
        )
        self.assertEqual((later - earlier).total_seconds(), 1800)

    def test_apia_date_line_skip_rejects_entire_missing_calendar_date(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            local_to_utc(
                "2011-12-30", "12:00:00", -13.8333, -171.75,
                "Apia, Samoa", timezone_id="Pacific/Apia",
            )

    def test_manual_offset_is_only_used_when_explicitly_supplied(self):
        result = local_to_utc(
            "2024-01-01", "12:00", 22.57, 88.36, "Kolkata",
            utc_offset_hours=5.5,
        )
        self.assertEqual(result.isoformat(), "2024-01-01T06:30:00+00:00")


if __name__ == "__main__":
    unittest.main()
