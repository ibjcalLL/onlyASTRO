import pytest
from core.kundali_sensitivity import compare_kundali_chart_snapshots
def test_reports_sign_changes_between_scenarios():
    r=compare_kundali_chart_snapshots({"ascendant":29.9,"positions":{"Moon":59.9}},{"ascendant":30.1,"positions":{"Moon":60.1}})
    assert r["ascendant_sign_changed"] and r["moon_sign_changed"]
def test_rejects_missing_moon():
    with pytest.raises(ValueError,match="Moon"): compare_kundali_chart_snapshots({"ascendant":1,"positions":{}},{"ascendant":2,"positions":{}})
