import unittest
from datetime import datetime,timezone
from core.astro_engine import calculate_chart,synthesize,remedies,julian_day,nakshatra_info
class EngineTests(unittest.TestCase):
 def setUp(self): self.chart=calculate_chart(datetime(1990,1,1,12,tzinfo=timezone.utc),22.5726,88.3639)
 def test_julian_day(self): self.assertAlmostEqual(julian_day(datetime(2000,1,1,12,tzinfo=timezone.utc)),2451545.0,places=4)
 def test_six_systems(self): self.assertEqual(len(self.chart["systems"]),6)
 def test_longitudes(self):
  for x in self.chart["positions"].values(): self.assertTrue(0<=x<360)
 def test_nakshatra(self): self.assertEqual(nakshatra_info(0)[0],"Ashwini")
 def test_report(self):
  r=synthesize(self.chart); self.assertTrue(r["strong"] and r["weak"] and r["problems"]); self.assertTrue(remedies(self.chart))
if __name__=="__main__": unittest.main()
