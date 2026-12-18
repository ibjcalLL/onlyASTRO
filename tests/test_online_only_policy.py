import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class OnlineOnlyPolicyTests(unittest.TestCase):
    def test_report_history_is_not_persisted_to_disk(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("reports.json", source)
        self.assertNotIn("json.dump", source)
        self.assertNotIn("json.load", source)
        self.assertIn("self.report_history=[]", source)
        self.assertIn("self.report_history.insert", source)

    def test_user_supplied_values_are_escaped_before_kivy_markup(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        self.assertIn('replace("[", "&bl;").replace("]", "&br;")', source)
        self.assertIn("safe_markup(data['name'])", source)
        self.assertIn("safe_markup(place)", source)
        self.assertIn('safe_markup(r.get("name",""))', source)

    def test_online_only_is_the_single_permanent_application_mode(self):
        app = (ROOT / "main.py").read_text(encoding="utf-8")
        places = (ROOT / "core" / "places.py").read_text(encoding="utf-8")
        policy = (ROOT / "ONLINE_ONLY_MODE.md").read_text(encoding="utf-8").lower()

        # Prevent reintroduction of runtime mode switches and alternate resolvers.
        forbidden_identifiers = (
            "offline_mode", "hybrid_mode", "cache_first",
            "cached_geocode", "offline_geocode", "manual_coordinate_mode",
        )
        for identifier in forbidden_identifiers:
            self.assertNotIn(identifier, app.lower())
            self.assertNotIn(identifier, places.lower())

        self.assertIn("httpsconnection", places.lower())
        self.assertIn("nominatim.openstreetmap.org", places)
        self.assertIn("return _online_lookup(query)", places)
        self.assertIn("there is no saved-place cache", policy)
        self.assertIn("one supported operating mode: **online-only**", policy)
        self.assertIn("internet connection is required", app.lower())

    def test_report_generation_always_resolves_place_online_first(self):
        source = (ROOT / "main.py").read_text(encoding="utf-8")
        start = source.index("    def _calculate(self,data,lang):")
        end = source.index("    def _error(self,message):", start)
        calculation = source[start:end]
        self.assertIn('lat,lon,place_label=geocode(data["place"])', calculation)
        self.assertLess(
            calculation.index('geocode(data["place"])'),
            calculation.index("calculate_chart("),
        )


if __name__ == "__main__":
    unittest.main()
