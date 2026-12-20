import pytest
from core.horoscope_matching_acceptance import REQUIRED,audit_matching_report
def test_empty_report_incomplete():
 r=audit_matching_report({}); assert not r["complete"] and r["automatic_marriage_recommendation"] is False
def test_all_requirements_must_be_true():
 p={k:True for k in REQUIRED}; assert audit_matching_report(p)["complete"]; p["manglik_assessed"]=False; assert "manglik_assessed" in audit_matching_report(p)["missing"]
def test_non_mapping_rejected():
 with pytest.raises(ValueError): audit_matching_report([])
