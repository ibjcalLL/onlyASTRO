import pytest

from core.cheshta_bala_contract import PLANETS
from core.cheshta_bala_provenance import retain_cheshta_bala_provenance


def values():
    return {planet: 30.0 for planet in PLANETS}


def call(data=None, **overrides):
    args = dict(convention="declared-tradition", source_reference="source-A",
                calculation_method="external-method-v1",
                motion_source_reference="motion-source-B")
    args.update(overrides)
    return retain_cheshta_bala_provenance(values() if data is None else data, **args)


def test_retains_all_seven_values_and_explicit_external_origin():
    result = call()
    assert set(result["planets"]) == set(PLANETS)
    assert result["input_origin"] == "caller_supplied_external_calculation"
    assert result["formula_implemented_here"] is False


def test_rejects_incomplete_planet_ledger():
    data = values()
    data.pop("Mars")
    with pytest.raises(ValueError, match="exactly seven"):
        call(data)


@pytest.mark.parametrize("value", [-0.1, 60.1, float("nan"), float("inf"), True])
def test_rejects_out_of_range_or_nonfinite_values(value):
    data = values()
    data["Saturn"] = value
    with pytest.raises((TypeError, ValueError)):
        call(data)


def test_rejects_missing_provenance():
    with pytest.raises(ValueError, match="motion_source_reference"):
        call(motion_source_reference=" ")
