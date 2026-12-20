from core.palmistry_engine import school_specific_lenses


def test_each_school_lens_discloses_interpretive_limits():
    lenses = school_specific_lenses({"life_line_quality": "clear", "mount_jupiter": "balanced"})
    assert len(lenses) == 5
    for lens in lenses.values():
        assert lens["focus"]
        assert lens["limit"]


def test_morphology_lens_reports_observations_without_health_or_fate_claims():
    lenses = school_specific_lenses({"palm_length_width_ratio": 1.5})
    modern = lenses["Modern descriptive morphology"]
    assert modern["observations"]["palm_length_width_ratio"] == 1.5
    assert "no personality, health or fate inference" in modern["limit"]
