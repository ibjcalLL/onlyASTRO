from core.kp_significators import build_significator_evidence


def test_kp_planet_evidence_includes_sub_sub_lord_occupancy_and_ownership():
    planetary = {
        "Sun": {"nakshatra_lord": "Mars", "sub_lord": "Venus", "sub_sub_lord": "Saturn"},
        "Mars": {"nakshatra_lord": "Mars", "sub_lord": "Saturn"},
        "Venus": {"nakshatra_lord": "Moon", "sub_lord": "Mercury"},
        "Saturn": {"nakshatra_lord": "Jupiter", "sub_lord": "Moon"},
        "Jupiter": {"nakshatra_lord": "Venus", "sub_lord": "Sun"},
    }
    significators = {
        "Sun": {"occupied_house": 1, "owned_houses": [5]},
        "Mars": {"occupied_house": 7, "owned_houses": [1, 8]},
        "Venus": {"occupied_house": 2, "owned_houses": [2, 7]},
        "Saturn": {"occupied_house": 10, "owned_houses": [10, 11]},
        "Jupiter": {"occupied_house": 9, "owned_houses": [9, 12]},
    }
    cusps = [
        {"house": i, "longitude": float(i * 30), "nakshatra_lord": "Mars",
         "sub_lord": "Venus", "sub_sub_lord": "Saturn"}
        for i in range(1, 13)
    ]
    result = build_significator_evidence(planetary, significators, cusps)
    sun = result["planetary"]["Sun"]
    assert sun["sub_sub_lord"] == "Saturn"
    assert sun["sub_sub_lord_occupied_houses"] == [10]
    assert sun["sub_sub_lord_owned_houses"] == [10, 11]
    assert {10, 11}.issubset(set(sun["evidence_house_union"]))
    cusp = result["cusps"][0]
    assert cusp["cusp_sub_sub_lord"] == "Saturn"
    assert cusp["sub_sub_lord_occupied_houses"] == [10]
    assert {10, 11}.issubset(set(cusp["linked_houses"]))


def test_kp_sub_sub_evidence_remains_empty_when_upstream_lord_is_missing():
    planetary = {"Sun": {"nakshatra_lord": "Mars", "sub_lord": "Venus"}}
    significators = {"Sun": {"occupied_house": 1}, "Mars": {"occupied_house": 2}}
    cusps = [
        {"house": i, "longitude": float(i * 30), "nakshatra_lord": "Mars",
         "sub_lord": "Venus"}
        for i in range(1, 13)
    ]
    result = build_significator_evidence(planetary, significators, cusps)
    assert result["planetary"]["Sun"]["sub_sub_lord"] is None
    assert result["planetary"]["Sun"]["sub_sub_lord_occupied_houses"] == []
    assert result["cusps"][0]["cusp_sub_sub_lord"] is None
