import pytest
from core.kundali_validation import validate_kundali_chart

def chart():
    return {"ascendant": 15.0, "julian_day": 2460000.5, "ayanamsa": 24.1,
            "positions": {p: i * 30.0 for i, p in enumerate(("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn"))}}

def test_valid_chart_contract():
    assert validate_kundali_chart(chart())["planet_count"] == 7

@pytest.mark.parametrize("field,value", [("ascendant", float("nan")), ("julian_day", True), ("ayanamsa", -1)])
def test_rejects_invalid_chart_metadata(field, value):
    data = chart(); data[field] = value
    with pytest.raises(ValueError): validate_kundali_chart(data)

def test_rejects_missing_or_invalid_planet():
    data = chart(); del data["positions"]["Moon"]
    with pytest.raises(ValueError, match="Moon"): validate_kundali_chart(data)
