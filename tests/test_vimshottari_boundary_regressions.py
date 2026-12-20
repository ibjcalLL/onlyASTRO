"""Boundary regression tests for the Vimshottari Dasha engine."""
import unittest
from datetime import datetime, timedelta, timezone

from core.dasha_engine import (
    DASHA_LORDS,
    DASHA_YEARS,
    NAKSHATRA_SPAN,
    calculate_vimshottari_timeline,
)


class VimshottariBoundaryRegressionTests(unittest.TestCase):
    BIRTH = datetime(2000, 1, 1, 12, tzinfo=timezone.utc)

    def timeline(self, longitude, reference=None, count=2):
        return calculate_vimshottari_timeline(
            longitude, self.BIRTH, reference or self.BIRTH,
            mahadasha_count=count,
        )

    def test_each_nakshatra_boundary_selects_the_new_lord_at_exact_boundary(self):
        epsilon = 1e-7
        for index in range(27):
            boundary = index * NAKSHATRA_SPAN
            expected = DASHA_LORDS[index % 9]
            with self.subTest(nakshatra=index + 1):
                exact = self.timeline(boundary)
                self.assertEqual(exact["nakshatra_index_1_based"], index + 1)
                self.assertEqual(exact["birth_mahadasha"], expected)
                self.assertEqual(exact["mahadashas"][0]["lord"], expected)
                if index:
                    before = self.timeline(boundary - epsilon)
                    self.assertEqual(before["birth_mahadasha"], DASHA_LORDS[(index - 1) % 9])
                    self.assertGreater(before["birth_balance_years"], 0.0)
                    self.assertLess(before["birth_balance_years"], 1e-5)

    def test_nakshatra_midpoint_has_half_of_birth_mahadasha_remaining(self):
        for index in range(27):
            lord = DASHA_LORDS[index % 9]
            midpoint = (index + 0.5) * NAKSHATRA_SPAN
            result = self.timeline(midpoint)
            self.assertAlmostEqual(
                result["birth_balance_years"], DASHA_YEARS[lord] / 2, places=7
            )

    def test_antardasha_sequence_starts_with_mahadasha_lord_and_sums_to_full_period(self):
        for index in range(27):
            lord = DASHA_LORDS[index % 9]
            result = self.timeline(index * NAKSHATRA_SPAN + 0.25, count=1)
            maha = result["mahadashas"][0]
            antars = maha["antardashas"]
            self.assertEqual(antars[0]["lord"], lord)
            self.assertEqual(len(antars), 9)
            self.assertAlmostEqual(
                sum(item["duration_years"] for item in antars),
                DASHA_YEARS[lord], places=6,
            )
            self.assertEqual(antars[0]["start_utc"], maha["start_utc"])
            self.assertEqual(antars[-1]["end_utc"], maha["end_utc"])

    def test_active_mahadasha_changes_at_exact_period_end(self):
        initial = self.timeline(0.0, count=2)
        first_end = datetime.fromisoformat(initial["mahadashas"][0]["end_utc"])
        before = self.timeline(
            0.0, reference=first_end - timedelta(microseconds=1), count=2
        )
        at = self.timeline(0.0, reference=first_end, count=2)
        self.assertEqual(before["active_mahadasha"]["lord"], "Ketu")
        self.assertEqual(at["active_mahadasha"]["lord"], "Venus")
        self.assertEqual(at["active_mahadasha"]["start_utc"], first_end.isoformat())

    def test_timezone_equivalent_birth_instants_produce_identical_periods(self):
        utc_birth = self.BIRTH
        offset_birth = datetime(
            2000, 1, 1, 17, 30, tzinfo=timezone(timedelta(hours=5, minutes=30))
        )
        utc = calculate_vimshottari_timeline(123.456, utc_birth, utc_birth, 3)
        offset = calculate_vimshottari_timeline(123.456, offset_birth, utc_birth, 3)
        self.assertEqual(utc["birth_mahadasha"], offset["birth_mahadasha"])
        self.assertEqual(utc["birth_balance_years"], offset["birth_balance_years"])
        self.assertEqual(utc["mahadashas"], offset["mahadashas"])


if __name__ == "__main__":
    unittest.main()
