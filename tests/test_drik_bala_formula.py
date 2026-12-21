import pytest
from core.drik_bala_formula import aspect_strength_virupas, calculate_drik_bala
from core.drik_bala_contract import PLANETS


@pytest.mark.parametrize("angle,expected", [
    (0, 0), (29.999, 0), (30, 0), (45, 7.5), (60, 15),
    (75, 30), (90, 45), (105, 37.5), (120, 30),
    (135, 15), (150, 0), (165, 30), (180, 60),
    (210, 45), (240, 30), (270, 15), (300, 0), (360, 0),
])
def test_general_bphs_degree_aspect_curve(angle, expected):
    assert aspect_strength_virupas(angle, "Sun") == pytest.approx(expected)


@pytest.mark.parametrize("planet,angle,expected", [
    ("Mars", 90, 60), ("Mars", 210, 60),
    ("Jupiter", 120, 60), ("Jupiter", 240, 60),
    ("Saturn", 60, 60), ("Saturn", 270, 60),
    ("Sun", 90, 45), ("Venus", 180, 60),
])
def test_raman_special_aspect_additions(planet, angle, expected):
    assert aspect_strength_virupas(angle, planet) == pytest.approx(expected)


def test_special_aspect_intervals_are_start_in_end_out():
    assert aspect_strength_virupas(120, "Mars") == pytest.approx(30)
    assert aspect_strength_virupas(240, "Mars") == pytest.approx(30)
    assert aspect_strength_virupas(150, "Jupiter") == pytest.approx(0)
    assert aspect_strength_virupas(270, "Jupiter") == pytest.approx(15)
    assert aspect_strength_virupas(90, "Saturn") == pytest.approx(45)
    assert aspect_strength_virupas(300, "Saturn") == pytest.approx(0)


def test_signed_drik_bala_is_computed_for_all_seven_planets():
    positions = dict(zip(PLANETS, [29.133333, 311.666667, 229.816667,
                                  180.55, 83.583333, 170.066667, 124.85]))
    classes = {
        "Sun": "malefic", "Moon": "benefic", "Mars": "malefic",
        "Mercury": "benefic", "Jupiter": "benefic",
        "Venus": "benefic", "Saturn": "malefic",
    }
    result = calculate_drik_bala(positions, influence_classification=classes)
    assert result["component"] == "Drik Bala"
    assert result["unit"] == "virupa"
    assert set(result["planets"]) == set(PLANETS)
    assert result["aspect_count"] == 42
    assert result["formula_implemented"] is True
    assert result["convention_id"].startswith("bphs_ch26_degree_curve_raman")
    assert any(row["drik_bala_virupas"] < 0 for row in result["planets"].values())
    assert any(row["drik_bala_virupas"] > 0 for row in result["planets"].values())


def test_chart_requires_explicit_classification_for_all_seven_planets():
    positions = {p: i * 30.0 for i, p in enumerate(PLANETS)}
    with pytest.raises(ValueError, match="exactly seven"):
        calculate_drik_bala(positions, influence_classification={"Sun": "benefic"})


def test_invalid_aspect_angle_is_rejected():
    with pytest.raises(ValueError):
        aspect_strength_virupas(float("nan"), "Sun")
