from core.kp_significators import build_significator_evidence


def test_kp_significator_evidence_traces_direct_and_star_links():
    planetary = {
        "Sun": {"nakshatra_lord": "Mars", "sub_lord": "Venus"},
        "Mars": {"nakshatra_lord": "Mars", "sub_lord": "Saturn"},
        "Venus": {"nakshatra_lord": "Moon", "sub_lord": "Mercury"},
    }
    significators = {
        "Sun": {"occupied_house": 1, "owned_houses": [5]},
        "Mars": {"occupied_house": 7, "owned_houses": [1, 8]},
        "Venus": {"occupied_house": 2, "owned_houses": [2, 7]},
    }
    cusps = [{
        "house": i, "longitude": float(i * 30),
        "nakshatra_lord": "Mars", "sub_lord": "Mars",
    } for i in range(1, 13)]

    result = build_significator_evidence(planetary, significators, cusps)
    sun = result["planetary"]["Sun"]
    assert sun["direct_occupied_houses"] == [1]
    assert sun["direct_owned_houses"] == [5]
    assert sun["planets_in_this_planet_star"] == ["Mars"]
    assert sun["star_occupancy_houses"] == [7]
    assert sun["star_ownership_houses"] == [1, 8]
    assert result["cusps"][0]["linked_houses"] == [1, 7, 8]


def test_kp_significator_evidence_requires_twelve_cusps():
    try:
        build_significator_evidence({}, {}, [])
    except ValueError as exc:
        assert "twelve" in str(exc)
    else:
        raise AssertionError("Expected exactly twelve cusps to be required.")
