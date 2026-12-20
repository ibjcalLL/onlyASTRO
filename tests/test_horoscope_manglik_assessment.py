import pytest
from core.horoscope_manglik_assessment import assess_manglik

def test_mars_house_indication_is_not_final_dosha_verdict():
    result = assess_manglik({"mars_house": 7}, "North Indian")
    assert result["status"] == "potential_manglik_indication"
    assert result["cancellation_status"] == "not_assessed"

def test_missing_mars_is_not_assessed():
    assert assess_manglik({}, "South Indian")["status"] == "not_assessed"

def test_invalid_house_rejected():
    with pytest.raises(ValueError):
        assess_manglik({"mars_house": 13}, "North Indian")

def test_cancellation_checks_preserved():
    checks = {"jupiter_aspect": "pending"}
    assert assess_manglik({"mars_house": 8}, "X", checks)["cancellation_checks"] == checks
