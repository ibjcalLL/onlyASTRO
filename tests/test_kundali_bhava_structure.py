import pytest
from core.kundali_bhava_analysis import build_bhava_structure

def test_returns_all_twelve_houses_in_sign_order():
    result=build_bhava_structure(15,{"Sun":10,"Moon":45})
    assert len(result["houses"])==12
    assert result["houses"][0]["sign"]=="Aries"
    assert result["houses"][1]["occupants"]==["Moon"]

def test_invalid_planet_longitude_rejected():
    with pytest.raises(ValueError,match="Moon"):
        build_bhava_structure(15,{"Moon":360})
