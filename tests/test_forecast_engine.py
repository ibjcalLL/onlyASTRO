import unittest
from datetime import date
from core.forecast_engine import build_future_forecast, _personal_year

class FutureForecastTests(unittest.TestCase):
    def setUp(self):
        self.chart={"ascendant":100.0,"strength_rows":[
            {"planet":"Jupiter","sign":"Cancer","house":9,"score":2},
            {"planet":"Saturn","sign":"Aries","house":8,"score":-1}]}
        self.remedies=[{"planet":"Saturn","yantra":"Shani Yantra",
            "mantra":("ॐ शनैश्चराय नमः","ওঁ শনৈশ্চরায় নমঃ","Om Shanaishcharaya Namah","Salutation to Shani.")}]
    def test_five_years_and_60_months_are_generated(self):
        report=build_future_forecast(self.chart,"1990-01-01",{"Pythagorean":{"life_path":2}}, {}, self.remedies, start_year=2027, years=5)
        self.assertIn("Year 2027",report)
        self.assertIn("Year 2031",report)
        self.assertIn("January 2027",report)
        self.assertIn("December 2031",report)
        self.assertEqual(report.count("Personal month:"),60)
        self.assertIn("MAJOR SIDEREAL SIGN-INGRESS EVENTS", report)
        self.assertIn("Dasha context:", report)
        self.assertIn("Major transits:", report)
        self.assertIn("Career & job:", report)
        self.assertIn("Marriage & relationships:", report)
        self.assertNotIn("Career & job: Career & job", report)
        self.assertIn("PROSPERITY & PRACTICAL ACTION PLAN",report)
        self.assertIn("Simple practice:",report)
        self.assertIn("Mantra (Devanagari):",report)
    def test_all_languages_and_remedies(self):
        for lang, expected in (("en","STRONG POINTS"),("bn","শক্তিশালী দিক"),("hi","मजबूत पक्ष")):
            report=build_future_forecast(self.chart,date(1990,1,1),None,{},self.remedies,lang,start_year=2027,years=5)
            self.assertIn(expected,report)
            self.assertIn("Shani Yantra",report)
            self.assertIn({"en":"PROSPERITY & PRACTICAL ACTION PLAN","bn":"সমৃদ্ধি ও বাস্তব কর্মপরিকল্পনা","hi":"समृद्धि और व्यावहारिक कार्ययोजना"}[lang],report)
    def test_missing_palms_are_not_invented(self):
        report=build_future_forecast(self.chart,"1990-01-01",None,{},[])
        self.assertIn("no reliable",report.lower())
        self.assertIn("no remedy has been invented",report.lower())
    def test_personal_year_is_stable(self):
        self.assertEqual(_personal_year(date(1990,1,1),2027),_personal_year(date(1990,1,1),2027))

if __name__=="__main__": unittest.main()
