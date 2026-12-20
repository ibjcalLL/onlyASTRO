import pytest

from core.jaimini_engine import arudha_padas, calculate_jaimini_layer


def test_arudha_padas_returns_all_twelve_house_padas():
    positions = {
        "Sun": 12.0, "Moon": 42.0, "Mars": 72.0, "Mercury": 102.0,
        "Jupiter": 132.0, "Venus": 162.0, "Saturn": 192.0, "Rahu": 222.0,
    }
    result = arudha_padas(positions)
    assert len(result["padas"]) == 12
    assert [row["house"] for row in result["padas"]] == list(range(1, 13))
    assert result["padas"][0]["sign_lord"] == "Mars"


def test_arudha_same_sign_projection_uses_tenth_from_projection():
    # Aries lord Mars in Aries: raw projection is Aries, so shift to Capricorn.
    positions = {
        "Sun": 120.0, "Moon": 150.0, "Mars": 10.0, "Mercury": 100.0,
        "Jupiter": 130.0, "Venus": 160.0, "Saturn": 190.0,
    }
    result = arudha_padas(positions)
    aries = result["padas"][0]
    assert aries["raw_arudha_sign"] == "Aries"
    assert aries["arudha_sign"] == "Capricorn"
    assert aries["exception_applied"] is True


def test_arudha_requires_all_sign_lord_positions():
    with pytest.raises(ValueError, match="Missing longitude"):
        arudha_padas({"Mars": 10.0})


def test_arudha_accepts_explicit_sign_lord_convention():
    positions = {
        "Sun": 120.0, "Moon": 150.0, "Mars": 10.0, "Mercury": 100.0,
        "Jupiter": 130.0, "Venus": 160.0, "Saturn": 190.0, "Rahu": 220.0,
    }
    custom = {
        "Aries": "Mars", "Taurus": "Venus", "Gemini": "Mercury",
        "Cancer": "Moon", "Leo": "Sun", "Virgo": "Mercury",
        "Libra": "Venus", "Scorpio": "Mars", "Sagittarius": "Jupiter",
        "Capricorn": "Saturn", "Aquarius": "Rahu", "Pisces": "Jupiter",
    }
    result = arudha_padas(positions, sign_lords=custom)
    assert result["padas"][10]["sign_lord"] == "Rahu"


def test_integrated_jaimini_layer_exposes_arudha_padas():
    positions = {
        "Sun": 12.0, "Moon": 42.0, "Mars": 72.0, "Mercury": 102.0,
        "Jupiter": 132.0, "Venus": 162.0, "Saturn": 192.0, "Rahu": 222.0,
    }
    result = calculate_jaimini_layer(positions, 10.0)
    assert len(result["arudha_padas"]["padas"]) == 12
