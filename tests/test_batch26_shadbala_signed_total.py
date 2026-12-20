import pytest
from core.shadbala_engine import calculate_shadbala, COMPONENTS, MINIMUM_RUPAS


def inputs():
    return {planet: {component: 10.0 for component in COMPONENTS} for planet in MINIMUM_RUPAS}


def test_shadbala_total_includes_signed_drik_component():
    data = inputs(); data["Sun"]["drik_bala"] = -5.0
    result = calculate_shadbala(data)["planets"]["Sun"]
    assert result["total_virupas"] == 45.0
    assert result["components_virupas"]["drik_bala"] == -5.0


def test_shadbala_rejects_negative_non_drik_component():
    data = inputs(); data["Moon"]["kala_bala"] = -0.1
    with pytest.raises(ValueError): calculate_shadbala(data)
