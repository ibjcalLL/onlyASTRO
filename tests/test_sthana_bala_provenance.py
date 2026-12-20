import pytest

import core.shadbala_engine as engine
from core.saptavargaja_bala import VARGAS


def classifications():
    return {
        planet: {varga: "own" for varga in VARGAS}
        for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
    }


def positions():
    return {
        "Sun": 10.0, "Moon": 33.0, "Mars": 298.0, "Mercury": 165.0,
        "Jupiter": 95.0, "Venus": 357.0, "Saturn": 200.0,
    }


def test_sthana_bala_wrapper_retains_saptavargaja_provenance():
    result = engine.calculate_sthana_bala_with_provenance(
        positions(), 0.0, classifications(),
        varga_convention="reviewed varga convention",
        varga_source_reference="Text edition and pages",
        varga_classification_method="independent seven-varga resolver",
    )
    assert result["status"] == "complete_for_supplied_varga_classifications"
    assert result["provenance"]["varga_convention"] == "reviewed varga convention"
    assert result["derived_components"]["saptavargaja_bala"]["details"]["planets"]["Sun"]["total_virupas"] == 210.0


def test_sthana_bala_wrapper_rejects_missing_provenance():
    with pytest.raises(ValueError, match="varga_source_reference"):
        engine.calculate_sthana_bala_with_provenance(
            positions(), 0.0, classifications(),
            varga_convention="convention",
            varga_source_reference=" ",
            varga_classification_method="method",
        )
