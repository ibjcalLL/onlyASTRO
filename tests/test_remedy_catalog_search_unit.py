import unittest

from core.remedy_catalog_search import search_remedy_entries


class RemedyCatalogSearchUnitTests(unittest.TestCase):
    def setUp(self):
        self.yantras = [
            {"name": "Sri Yantra", "purpose": "Meditation"},
            {"name": "Maha Mrityunjaya Yantra", "purpose": "Traditional worship"},
        ]
        self.mantras = [
            {"name": "Maha Mrityunjaya Mantra", "language": "Sanskrit"},
            {"name": "Gayatri Mantra", "language": "Sanskrit"},
        ]

    def test_empty_query_returns_copies_in_original_order(self):
        result = search_remedy_entries("  ", self.yantras, self.mantras)
        self.assertEqual(result["yantras"], self.yantras)
        self.assertEqual(result["mantras"], self.mantras)
        self.assertIsNot(result["yantras"], self.yantras)

    def test_case_insensitive_trimmed_search(self):
        result = search_remedy_entries("  SRI ", self.yantras, self.mantras)
        self.assertEqual([x["name"] for x in result["yantras"]], ["Sri Yantra"])
        self.assertEqual(result["mantras"], [])

    def test_searches_all_string_fields(self):
        result = search_remedy_entries("sanskrit", self.yantras, self.mantras)
        self.assertEqual(result["yantras"], [])
        self.assertEqual(len(result["mantras"]), 2)

    def test_non_mapping_entries_do_not_raise(self):
        result = search_remedy_entries("match", [None, "text"], [{"name": "Match"}])
        self.assertEqual(result["yantras"], [])
        self.assertEqual(result["mantras"], [{"name": "Match"}])


if __name__ == "__main__":
    unittest.main()
