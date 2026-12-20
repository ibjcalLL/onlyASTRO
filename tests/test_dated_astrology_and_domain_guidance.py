"""Regression tests for date-based Dasha, sidereal transits and domain guidance."""
import unittest
from datetime import datetime, timezone

from core.astro_engine import ayanamsa
from core.dasha_engine import calculate_vimshottari_timeline
from core.transit_engine import calculate_transit_snapshot, calculate_transit_events
from core.domain_remedies import build_domain_remedy_guidance


class DatedDashaTests(unittest.TestCase):
    def test_lahiri_iena_mean_ayanamsa_uses_published_polynomial(self):
        # IENA formula: 22°27′37.65″ + 5025.75″T + 1.11″T²,
        # where T is in 36525-day centuries from JD 2415020.0.
        self.assertAlmostEqual(ayanamsa(2415020.0), 22.4604583333, places=8)
        # Historical IENA comparison epochs documented in Swiss Ephemeris
        # Appendix E (mean Lahiri/ICRC polynomial, not modern true Lahiri).
        self.assertAlmostEqual(ayanamsa(2433282.42345905), 23.1585533205, places=8)
        self.assertAlmostEqual(ayanamsa(2441682.99403101), 23.4797232742, places=8)
        self.assertAlmostEqual(ayanamsa(2442048.23622979), 23.4936879250, places=8)
        self.assertAlmostEqual(
            ayanamsa(2451545.0), 23 + 51 / 60 + 24.51 / 3600, places=8
        )
        self.assertAlmostEqual(
            ayanamsa(2460676.5), 24.2060017482, places=8
        )
        self.assertGreater(ayanamsa(2451545.0), ayanamsa(2415020.0))
        self.assertGreater(ayanamsa(2488070.0), ayanamsa(2451545.0))

    def test_mahadasha_and_antardasha_periods_are_contiguous_and_dated(self):
        birth = datetime(1990, 1, 1, 12, tzinfo=timezone.utc)
        result = calculate_vimshottari_timeline(100.0, birth, birth, mahadasha_count=9)
        periods = result["mahadashas"]
        self.assertEqual(len(periods), 9)
        self.assertEqual(periods[0]["lord"], result["birth_mahadasha"])
        self.assertLess(datetime.fromisoformat(periods[0]["start_utc"]), birth)
        self.assertEqual(len(periods[0]["antardashas"]), 9)
        self.assertEqual(result["active_mahadasha"]["lord"], periods[0]["lord"])
        for current, following in zip(periods, periods[1:]):
            self.assertEqual(current["end_utc"], following["start_utc"])
        self.assertAlmostEqual(
            sum(item["duration_years"] for item in periods[0]["antardashas"]),
            periods[0]["duration_years"], places=7
        )

    def test_chart_contains_dated_vimshottari_timeline(self):
        from core.astro_engine import calculate_chart
        birth = datetime(1990, 1, 1, 12, tzinfo=timezone.utc)
        chart = calculate_chart(birth, 22.5726, 88.3639)
        timeline = chart["systems"]["Vimshottari Dasha"]["timeline"]
        self.assertEqual(timeline["system"], "Vimshottari Dasha")
        self.assertTrue(timeline["mahadashas"])
        self.assertIn("ayanamsa_model", chart)

    def test_birth_boundary_and_antardasha_transition_are_exact(self):
        from datetime import timedelta

        birth = datetime(2000, 1, 1, tzinfo=timezone.utc)
        result = calculate_vimshottari_timeline(
            0.0, birth, birth, mahadasha_count=2
        )
        first = result["mahadashas"][0]
        subperiods = first["antardashas"]
        self.assertEqual(first["lord"], "Ketu")
        self.assertEqual(first["start_utc"], birth.isoformat())
        self.assertEqual(result["active_mahadasha"]["lord"], "Ketu")
        self.assertEqual(result["active_antardasha"]["lord"], "Ketu")
        self.assertEqual(
            first["end_utc"],
            (birth + timedelta(days=7 * 365.2425)).isoformat()
        )
        self.assertEqual(
            subperiods[0]["end_utc"], subperiods[1]["start_utc"]
        )
        transition = datetime.fromisoformat(subperiods[0]["end_utc"])
        at_transition = calculate_vimshottari_timeline(
            0.0, birth, transition, mahadasha_count=2
        )
        self.assertEqual(at_transition["active_mahadasha"]["lord"], "Ketu")
        self.assertEqual(at_transition["active_antardasha"]["lord"], "Venus")

    def test_invalid_moon_longitude_and_naive_birth_time_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_vimshottari_timeline(360, datetime(2000, 1, 1, tzinfo=timezone.utc))
        with self.assertRaises(ValueError):
            calculate_vimshottari_timeline(10, datetime(2000, 1, 1))


class SiderealTransitTests(unittest.TestCase):
    def test_snapshot_rejects_non_finite_or_non_numeric_natal_ascendant(self):
        moment = datetime(2027, 1, 15, 12, tzinfo=timezone.utc)
        for value in (float("nan"), float("inf"), float("-inf")):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    calculate_transit_snapshot(moment, value)
        for value in (True, "90", None):
            with self.subTest(value=value):
                with self.assertRaises(TypeError):
                    calculate_transit_snapshot(moment, value)

    def test_event_search_rejects_invalid_numeric_controls(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        end = datetime(2025, 1, 10, tzinfo=timezone.utc)
        for value in (float("nan"), float("inf"), float("-inf"), True):
            with self.subTest(step_days=value):
                with self.assertRaises((TypeError, ValueError)):
                    calculate_transit_events(start, end, step_days=value)
            with self.subTest(precision_seconds=value):
                with self.assertRaises((TypeError, ValueError)):
                    calculate_transit_events(start, end, precision_seconds=value)

    def test_event_search_requires_a_collection_of_supported_planet_names(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        end = datetime(2025, 1, 10, tzinfo=timezone.utc)
        for value in ("Saturn", None, [1], ["Saturn", None]):
            with self.subTest(planets=value):
                with self.assertRaises((TypeError, ValueError)):
                    calculate_transit_events(start, end, planets=value)

    def test_event_search_deduplicates_planets_and_accepts_generators(self):
        start = datetime(2025, 1, 1, tzinfo=timezone.utc)
        end = datetime(2025, 1, 10, tzinfo=timezone.utc)
        result = calculate_transit_events(
            start, end, planets=(planet for planet in ("Saturn", "Saturn"))
        )
        self.assertIsInstance(result, list)

    def test_saturn_sidereal_ingress_matches_2025_reference_window(self):
        start = datetime(2025, 3, 28, tzinfo=timezone.utc)
        end = datetime(2025, 3, 31, tzinfo=timezone.utc)
        events = calculate_transit_events(start, end, planets=("Saturn",))
        self.assertEqual(len(events), 1)
        event = events[0]
        self.assertEqual(event["from_sign"], "Aquarius")
        self.assertEqual(event["to_sign"], "Pisces")
        self.assertEqual(event["direction"], "direct")
        reference = datetime(2025, 3, 29, 16, 15, tzinfo=timezone.utc)
        actual = datetime.fromisoformat(event["moment_utc"])
        self.assertLess(abs((actual - reference).total_seconds()), 18 * 3600)
        self.assertEqual(event["sampling_interval_days"], 1.0)
        self.assertEqual(event["root_precision_seconds"], 1.0)
        self.assertIn("not a guarantee", event["precision_note"])

    def test_jupiter_retrograde_reentry_is_reported_separately(self):
        start = datetime(2025, 12, 4, tzinfo=timezone.utc)
        end = datetime(2025, 12, 6, tzinfo=timezone.utc)
        events = calculate_transit_events(start, end, planets=("Jupiter",))
        self.assertEqual(len(events), 1)
        event = events[0]
        self.assertEqual(event["from_sign"], "Cancer")
        self.assertEqual(event["to_sign"], "Gemini")
        self.assertEqual(event["direction"], "retrograde")
        reference = datetime(2025, 12, 5, 11, 55, tzinfo=timezone.utc)
        actual = datetime.fromisoformat(event["moment_utc"])
        self.assertLess(abs((actual - reference).total_seconds()), 18 * 3600)

    def test_transit_positions_are_sidereal_and_date_stamped(self):
        moment = datetime(2027, 1, 15, 12, tzinfo=timezone.utc)
        result = calculate_transit_snapshot(moment, 100.0)
        self.assertEqual(result["date_utc"], moment.isoformat())
        self.assertEqual(result["ayanamsa_model"], "Lahiri IENA mean polynomial")
        self.assertIn("Jupiter", result["positions_sidereal"])
        self.assertIn("Saturn", result["whole_sign_houses_from_natal_ascendant"])
        self.assertTrue(result["parashari_sign_aspects"])
        for house in result["whole_sign_houses_from_natal_ascendant"].values():
            self.assertIn(house, range(1, 13))


class DomainGuidanceTests(unittest.TestCase):
    def test_numerology_number_maps_to_traceable_graha_devotion(self):
        report = build_domain_remedy_guidance(
            {"Indian Ank Jyotish (birth-number layer)": {"moolank": 1}}, {}, "en"
        )
        self.assertIn("Number 1", report)
        self.assertIn("Sun", report)
        self.assertIn("ॐ सूर्याय नमः", report)

    def test_pythagorean_values_are_not_mislabelled_as_indian_graha_remedies(self):
        report = build_domain_remedy_guidance(
            {"Pythagorean": {"life_path": 1}}, {}, "en"
        )
        self.assertNotIn("Traditional graha link: Sun", report)
        self.assertIn("Pythagorean and Chaldean values are not converted", report)

    def test_rahu_mapping_does_not_invent_uncatalogued_mantra_or_yantra(self):
        report = build_domain_remedy_guidance(
            {"Indian Ank Jyotish (birth-number layer)": {"moolank": 4}}, {}, "en"
        )
        self.assertIn("Rahu", report)
        self.assertIn("no curated mantra/yantra entry", report.lower())

    def test_palm_observations_get_practical_guidance_not_invented_rituals(self):
        report = build_domain_remedy_guidance(
            {}, {"left": {"head_line": "straight"}, "right": {}}, "en"
        )
        self.assertIn("analysis", report.lower())
        self.assertIn("No universal ritual remedy", report)
        self.assertNotIn("gemstone prescription", report.lower())


class ForecastIntegrationTests(unittest.TestCase):
    def test_forecast_shows_dated_dasha_window_and_sidereal_transit_snapshots(self):
        from core.astro_engine import calculate_chart
        from core.forecast_engine import build_future_forecast
        birth = datetime(1990, 1, 1, 12, tzinfo=timezone.utc)
        chart = calculate_chart(birth, 22.5726, 88.3639)
        report = build_future_forecast(
            chart, birth.date(), {}, {}, [], lang="en",
            start_year=2027, years=1, forecast_kind="monthly"
        )
        self.assertIn("DASHA PERIODS OVER THE SELECTED FORECAST YEARS", report)
        self.assertIn("Antardasha", report)
        self.assertIn("Sidereal transit snapshot (15th, 12:00 UTC)", report)


if __name__ == "__main__":
    unittest.main()
