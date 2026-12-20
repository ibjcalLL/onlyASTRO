import unittest
from core.remedy_catalog import YANTRAS
from core.yantra_diagrams import YANTRA_DIAGRAMS
from core.yantra_diagram_validation import validate_diagram_registry

class YantraDiagramValidationTests(unittest.TestCase):
    def test_catalogue_diagrams_are_registered(self):
        self.assertEqual(validate_diagram_registry(YANTRAS, YANTRA_DIAGRAMS), [])

    def test_missing_diagram_is_reported(self):
        self.assertTrue(validate_diagram_registry(YANTRAS[:1], {}))

if __name__ == "__main__":
    unittest.main()
