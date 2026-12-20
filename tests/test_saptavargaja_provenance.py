import pytest

from core.saptavargaja_bala import VARGAS
from core.saptavargaja_provenance import calculate_saptavargaja_bala_with_provenance


def classifications(label="own"):
    return {
        planet: {varga: label for varga in VARGAS}
        for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
    }


def test_saptavargaja_provenance_is_preserved_without_claiming_derivation():
    result = calculate_saptavargaja_bala_with_provenance(
        classifications(),
        convention="BPHS-based reviewed convention",
        source_reference="Named edition, chapter and page",
        classification_method="Validated D1/D2/D3/D7/D9/D12/D30 dignity resolver",
    )
    assert result["status"] == "classified_input_aggregation_with_provenance"
    assert result["provenance"]["convention"] == "BPHS-based reviewed convention"
    assert result["provenance"]["source_reference"] == "Named edition, chapter and page"
    assert "does not derive" in result["provenance"]["input_boundary"]


@pytest.mark.parametrize(
    "field",
    ["convention", "source_reference", "classification_method"],
)
def test_saptavargaja_provenance_requires_all_metadata(field):
    metadata = {
        "convention": "convention",
        "source_reference": "source",
        "classification_method": "method",
    }
    metadata[field] = " "
    with pytest.raises(ValueError, match=field):
        calculate_saptavargaja_bala_with_provenance(classifications(), **metadata)


def test_saptavargaja_provenance_does_not_bypass_classification_validation():
    data = classifications()
    del data["Saturn"]["navamsa"]
    with pytest.raises(ValueError, match="missing vargas"):
        calculate_saptavargaja_bala_with_provenance(
            data, convention="convention", source_reference="source",
            classification_method="method",
        )
