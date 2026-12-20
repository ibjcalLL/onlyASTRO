import unittest
from datetime import datetime,timezone
from core.astro_engine import calculate_chart,synthesize,remedies,julian_day,nak_info,ascendant
class EngineTests(unittest.TestCase):
 def setUp(self): self.chart=calculate_chart(datetime(1990,1,1,12,tzinfo=timezone.utc),22.5726,88.3639)
 def test_julian_day(self): self.assertAlmostEqual(julian_day(datetime(2000,1,1,12,tzinfo=timezone.utc)),2451545.0,places=4)
 def test_ascendant_j2000_sidereal_time_reference(self):
  # IAU 1982 GMST at J2000.0 is 18h 41m 50.54841s.
  self.assertAlmostEqual(ascendant(2451545.0,0.0,0.0),191.377875,places=4)
 def test_ascendant_does_not_silently_clip_high_latitudes(self):
  self.assertNotAlmostEqual(
   ascendant(2451545.0,70.0,0.0),
   ascendant(2451545.0,66.0,0.0),
   places=2
  )
  with self.assertRaises(ValueError): ascendant(2451545.0,90.0,0.0)
  with self.assertRaises(ValueError): ascendant(2451545.0,-91.0,0.0)
 def test_expanded_astrology_methods(self):
  systems=self.chart["systems"]
  self.assertGreaterEqual(len(systems),12)
  self.assertIn("Vedic Navamsa (D9)",systems)
  self.assertIn("Western Planetary Aspects",systems)
  self.assertIn("Parashari Graha Drishti",systems)
  self.assertIn("Planetary Dignity",systems)
  self.assertIn("Annual Profection",systems)
  self.assertEqual(set(systems["Vedic Navamsa (D9)"]["planetary_signs"]),set(self.chart["positions"]))
  self.assertIsNotNone(systems["Western Planetary Aspects"]["aspects"])
 def test_longitudes(self):
  for x in self.chart["positions"].values(): self.assertTrue(0<=x<360)
 def test_nakshatra(self): self.assertEqual(nak_info(0)[0],"Ashwini")
 def test_nakshatra_pada_and_lord_boundaries(self):
  self.assertEqual(nak_info(0.0)[:3],("Ashwini",1,"Ketu"))
  self.assertEqual(nak_info(3.3333333333333335)[1],2)
  self.assertEqual(nak_info(13.333333333333334)[:3],("Bharani",1,"Venus"))
  self.assertEqual(nak_info(26.666666666666668)[:3],("Krittika",1,"Sun"))
  self.assertEqual(nak_info(360.0)[:3],("Ashwini",1,"Ketu"))
 def test_report(self):
  r=synthesize(self.chart); self.assertTrue(r["strong"] and r["weak"] and r["problems"]); self.assertTrue(remedies(self.chart))
if __name__=="__main__": unittest.main()
