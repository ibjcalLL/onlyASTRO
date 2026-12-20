import pytest

from core.drik_bala_contract import PLANETS
from core.shadbala_drik_adapter import calculate_shadbala_with_signed_drik


def base_inputs():
    return {p: {"sthana_bala": 10, "dig_bala": 10, "kala_bala": 10,
                "cheshta_bala": 10, "naisargika_bala": 10, "drik_bala": 0}
            for p in PLANETS}


def signed_result(value=12.5):
    return {"status": "signed_drik_aspect_aggregation", "unit": "virupa",
            "classification_source": "caller_supplied", "strength_policy": "linear",
            "planets": {p: {"drik_bala_virupas": value, "contributions": []} for p in PLANETS}}


def test_adapter_injects_signed_drik_and_preserves_provenance():
    inputs = base_inputs()
    result = calculate_shadbala_with_signed_drik(inputs, signed_result(-7.5))
    assert result["planets"]["Sun"]["components_virupas"]["drik_bala"] == -7.5
    assert result["planets"]["Sun"]["total_virupas"] == 42.5
    assert result["drik_bala_provenance"]["Sun"]["classification_source"] == "caller_supplied"
    assert inputs["Sun"]["drik_bala"] == 0


def test_adapter_rejects_missing_planet():
    data = signed_result()
    del data["planets"]["Saturn"]
    with pytest.raises(ValueError, match="exactly seven"):
        calculate_shadbala_with_signed_drik(base_inputs(), data)


def test_adapter_rejects_wrong_unit_or_status():
    data = signed_result()
    data["unit"] = "rupa"
    with pytest.raises(ValueError, match="unit"):
        calculate_shadbala_with_signed_drik(base_inputs(), data)


def test_adapter_rejects_non_numeric_drik_value():
    data = signed_result()
    data["planets"]["Sun"]["drik_bala_virupas"] = float("nan")
    with pytest.raises(ValueError, match="finite"):
        calculate_shadbala_with_signed_drik(base_inputs(), data)
