from core.kundali_acceptance import audit_kundali_report
def test_requires_eight_sections_and_method_disclosure():
    report="Rashi Chart Navamsa Chart Planetary Positions Lagna Nakshatra Vimshottari Dasha Yoga Bhava Analysis. Approximate method."
    assert audit_kundali_report(report)["valid"]
def test_missing_section_fails():
    r=audit_kundali_report("Rashi Chart. Approximate.")
    assert not r["valid"] and "BHAVA ANALYSIS" in r["missing_sections"]
