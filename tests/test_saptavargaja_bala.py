import pytest

from core.saptavargaja_bala import (
    DIGNITY_VIRUPAS,
    VARGAS,
    calculate_saptavargaja_bala,
)


def sample_inputs(label="own"):
    return {
        planet: {varga: label for varga in VARGAS}
        for planet in ("Sun", "Moon", "Mars", "Mercury", "Jupiter", "Venus", "Saturn")
    }


def test_saptavargaja_bala_sums_all_seven_classical_vargas():
    result = calculate_saptavargaja_bala(sample_inputs("moolatrikona"))
    assert result["component"] == "Saptavargaja Bala"
    assert result["status"] == "classified_input_aggregation"
    assert result["planets"]["Sun"]["total_virupas"] == 315.0
    assert result["planets"]["Sun"]["total_rupas"] == 5.25
    assert set(result["planets"]["Sun"]["varga_virupas"]) == set(VARGAS)


@pytest.mark.parametrize("label,score", DIGNITY_VIRUPAS.items())
def test_saptavargaja_bala_uses_bphs_dignity_weights(label, score):
    result = calculate_saptavargaja_bala(sample_inputs(label))
    assert result["planets"]["Moon"]["total_virupas"] == score * 7


def test_saptavargaja_bala_rejects_missing_planets_and_vargas():
    values = sample_inputs()
    del values["Saturn"]
    with pytest.raises(ValueError, match="missing planets"):
        calculate_saptavargaja_bala(values)
    values = sample_inputs()
    del values["Sun"]["hora"]
    with pytest.raises(ValueError, match="missing vargas"):
        calculate_saptavargaja_bala(values)


def test_saptavargaja_bala_rejects_extra_or_unknown_classifications():
    values = sample_inputs()
    values["Pluto"] = dict(values["Sun"])
    with pytest.raises(ValueError, match="unsupported planets"):
        calculate_saptavargaja_bala(values)
    values = sample_inputs()
    values["Sun"]["rasi"] = "exalted"
    with pytest.raises(ValueError, match="dignity"):
        calculate_saptavargaja_bala(values)


def test_saptavargaja_bala_exposes_each_varga_score():
    values = sample_inputs()
    values["Sun"]["rasi"] = "moolatrikona"
    values["Sun"]["hora"] = "great_friend"
    result = calculate_saptavargaja_bala(values)
    row = result["planets"]["Sun"]
    assert row["varga_virupas"]["rasi"] == 45.0
    assert row["varga_virupas"]["hora"] == 20.0
    assert row["total_virupas"] == 45 + 20 + 5 * 30


def test_saptavargaja_bala_rejects_non_text_dignity_labels():
    values = sample_inputs()
    values["Sun"]["rasi"] = ["own"]
    with pytest.raises(TypeError, match="label must be text"):
        calculate_saptavargaja_bala(values)
