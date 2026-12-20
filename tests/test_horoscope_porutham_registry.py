import pytest
from core.horoscope_porutham_registry import RULES, porutham_rule_registry, validate_porutham_results

def test_registry_has_unique_stable_keys():
    keys = [r.key for r in RULES]
    assert len(keys) == len(set(keys))
    assert {"rajju", "vedha", "mahendra", "stree_deergha"} <= set(keys)

def test_missing_rules_are_not_silently_failed():
    result = validate_porutham_results({"dina": {"status": "pass"}})
    assert result["dina"]["status"] == "pass"
    assert result["rajju"]["status"] == "not_assessed"

def test_unknown_rule_rejected():
    with pytest.raises(ValueError):
        validate_porutham_results({"invented": {}})

def test_registry_exposes_input_requirements():
    assert "bride_nakshatra" in porutham_rule_registry()[0]["required_inputs"]
