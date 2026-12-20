import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.capture_jpl_horizons_suite import (
    SUPPORTED_TARGETS,
    capture_suite,
)


class JplHorizonsCaptureSuiteTests(unittest.TestCase):
    def test_catalog_covers_sun_moon_and_all_supported_planets(self):
        self.assertEqual(
            list(SUPPORTED_TARGETS),
            ["Sun", "Moon", "Mercury", "Venus", "Mars", "Jupiter",
             "Saturn", "Uranus", "Neptune", "Pluto"],
        )

    def test_captures_selected_bodies_to_separate_json_files(self):
        with tempfile.TemporaryDirectory() as directory:
            def fake_capture(target, name, start, stop, step):
                return {
                    "target": name, "target_id": target, "start": start,
                    "stop": stop, "step": step, "values": [],
                }

            with patch(
                "tools.capture_jpl_horizons_suite.capture_fixture",
                side_effect=fake_capture,
            ) as capture:
                paths = capture_suite(
                    "2020-01-01", "2020-01-03", "1d", directory,
                    ["Sun", "Mars"],
                )

            self.assertEqual([path.name for path in paths], [
                "jpl_horizons_sun.json", "jpl_horizons_mars.json"
            ])
            self.assertEqual(capture.call_count, 2)
            self.assertEqual(
                __import__("json").loads(Path(paths[1]).read_text())["target_id"],
                "499",
            )

    def test_rejects_unknown_or_empty_body_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaises(ValueError):
                capture_suite("2020-01-01", "2020-01-02", "1d", directory, ["Earth"])
            with self.assertRaises(ValueError):
                capture_suite("2020-01-01", "2020-01-02", "1d", directory, [])


if __name__ == "__main__":
    unittest.main()
