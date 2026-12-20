import pytest

from core.shadbala_provenance import COMPONENTS, PLANETS, validate_shadbala_payload


def payload():
    return {planet: {component: 12 for component in COMPONENTS} for planet in PLANETS}


def test_complete_payload_is_normalized():
    result = validate_shadbala_payload(payload(), convention="test lineage")
    assert result["planets"]["Sun"]["total_virupas"] == 72
    assert result["planets"]["Sun"]["total_rupas"] == 1.2
    assert result["source_kind"] == "supplied"


def test_missing_planet_or_component_is_rejected():
    values = payload()
    del values["Saturn"]
    with pytest.raises(ValueError):
        validate_shadbala_payload(values, convention="test")
    values = payload()
    del values["Sun"]["drik_bala"]
    with pytest.raises(ValueError):
        validate_shadbala_payload(values, convention="test")


def test_rejects_bool_negative_and_infinite_values():
    for invalid in (True, -1, float("inf")):
        values = payload()
        values["Mars"]["dig_bala"] = invalid
        with pytest.raises((TypeError, ValueError)):
            validate_shadbala_payload(values, convention="test")


def test_source_kind_is_explicitly_constrained():
    with pytest.raises(ValueError):
        validate_shadbala_payload(payload(), convention="test", source_kind="guess")
