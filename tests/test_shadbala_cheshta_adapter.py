import pytest

from core.cheshta_bala_contract import PLANETS
from core.shadbala_engine import COMPONENTS
from core.shadbala_cheshta_adapter import calculate_shadbala_with_cheshta_provenance


def components():
    return {p: {name: 10.0 for name in COMPONENTS if name != "cheshta_bala"}
            for p in PLANETS}


def values():
    return {p: 25.0 for p in PLANETS}


def run(other=None, cheshta=None):
    return calculate_shadbala_with_cheshta_provenance(
        components() if other is None else other,
        values() if cheshta is None else cheshta,
        convention="declared-convention", source_reference="formula-source",
        calculation_method="caller-method", motion_source_reference="motion-source",
    )


def test_adapter_inserts_cheshta_and_preserves_provenance():
    result = run()
    for planet in PLANETS:
        assert result["planets"][planet]["components_virupas"]["cheshta_bala"] == 25.0
    evidence = result["derived_components"]["cheshta_bala"]["details"]
    assert evidence["input_origin"] == "caller_supplied_external_calculation"
    assert evidence["formula_implemented_here"] is False


def test_adapter_rejects_missing_non_cheshta_component():
    data = components()
    data["Sun"].pop("kala_bala")
    with pytest.raises(ValueError, match="five non-Cheshta"):
        run(other=data)


def test_adapter_rejects_missing_planet_or_invalid_cheshta():
    data = values()
    data.pop("Moon")
    with pytest.raises(ValueError, match="exactly seven"):
        run(cheshta=data)
    data = values()
    data["Moon"] = -1
    with pytest.raises(ValueError, match="0..60"):
        run(cheshta=data)
