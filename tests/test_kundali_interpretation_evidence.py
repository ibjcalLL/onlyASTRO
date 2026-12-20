import pytest
from core.kundali_interpretation_evidence import make_kundali_evidence,validate_kundali_evidence
def test_traditional_claim_requires_convention():
    with pytest.raises(ValueError,match="convention"): make_kundali_evidence("traditional_interpretation","Traditional reading")
def test_evidence_kinds_remain_distinct():
    r=validate_kundali_evidence([{"kind":"calculated_placement","statement":"Moon is in Taurus."},{"kind":"uncertainty","statement":"Birth time is approximate."}])
    assert [x["kind"] for x in r["items"]]==["calculated_placement","uncertainty"]
