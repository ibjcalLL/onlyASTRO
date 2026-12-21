import unittest
from core.output_localization import localize_report_output

class ReportLanguageLocalizationTests(unittest.TestCase):
    def test_supported_bengali_language_localizes_output(self):
        result=localize_report_output("Supportive in this simplified natal model.","bn")
        self.assertNotEqual(result,"Supportive in this simplified natal model.")
    def test_unknown_language_falls_back_without_crashing(self):
        result=localize_report_output("Plain text","xx")
        self.assertIsInstance(result,str)
        self.assertTrue(result)

if __name__=="__main__": unittest.main()
