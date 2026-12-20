"""Regression coverage for evidence-led comparative synthesis."""
from core.integrated_engine import build_integrated_comparison


def test_cross_domain_agreement_counts_each_tradition_once():
    chart = {"strength_rows": [{"planet": "Mercury", "score": 2}], "systems": {}}
    numerology = {"Pythagorean": {"life_path": 5}}
    palms = {"left": {"head_line": "straight"}, "right": {}}
    result = build_integrated_comparison(chart, numerology, palms)
    communication = next(x for x in result["shared_themes"] if x["theme"] == "communication")
    assert communication["agreement_count"] == 2
    assert set(communication["domains"]) == {"Astrology", "Numerology"}


def test_cross_domain_tensions_are_reported_without_calling_them_contradictions():
    result = build_integrated_comparison(
        {"strength_rows": [{"planet": "Saturn", "score": 2}]},
        {"Pythagorean": {"life_path": 5}},
        {"left": {"fate_line": "clear", "thumb": "flexible"}},
    )
    assert any(set(item["themes"]) == {"discipline", "flexibility"}
               for item in result["tensions"])
    assert all("not a logical contradiction" in item["note"]
               for item in result["tensions"])


def test_time_horizons_are_separated_and_static_methods_do_not_claim_forecasts():
    result = build_integrated_comparison({}, {}, {})
    temporal = result["temporal_scope"]
    assert temporal["timing_data_available"] is False
    assert "No current-period conclusion" in temporal["current_period"]
    assert "No future event" in temporal["future_period"]


def test_missing_domains_reduce_coverage_without_inventing_agreement():
    result = build_integrated_comparison({}, {}, {})
    assert result["available_domains"] == 0
    assert result["shared_themes"] == []
    assert result["agreement_strength"] == "No cross-domain thematic overlap identified"
