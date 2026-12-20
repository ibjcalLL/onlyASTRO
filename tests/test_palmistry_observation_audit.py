from core.palmistry_engine import analyze_hand_observations


def test_observation_audit_reports_typographical_fields():
    result = analyze_hand_observations({
        "life_line_quality": "clear",
        "mount_jupitar": "prominent",
    })
    assert result["line_quality"]["life_line"] == "clear"
    assert result["unrecognized_fields"] == ["mount_jupitar"]


def test_observation_audit_accepts_known_legacy_descriptors():
    result = analyze_hand_observations({
        "hand_shape": "Earth",
        "life_line": "deep",
        "mounts": ["Jupiter"],
    })
    assert result["unrecognized_fields"] == []
