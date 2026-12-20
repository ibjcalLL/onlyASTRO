from core.kundali_acceptance import audit_kundali_report

def test_title_case_approximate_disclosure_is_recognized():
    report = "Rashi Chart Navamsa Chart Planetary Positions Lagna Nakshatra Vimshottari Dasha Yoga Bhava Analysis. Approximate method."
    result = audit_kundali_report(report)
    assert result["valid"] is True
    assert result["method_limit_disclosed"] is True

def test_uppercase_limitation_disclosure_is_recognized():
    report = "Rashi Chart Navamsa Chart Planetary Positions Lagna Nakshatra Vimshottari Dasha Yoga Bhava Analysis. LIMITATION: approximate method."
    assert audit_kundali_report(report)["valid"] is True
