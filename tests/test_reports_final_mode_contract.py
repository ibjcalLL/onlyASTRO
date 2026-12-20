from core.report_modes import build_overall_prediction
from core.report_policy import required_report_fields


def test_overall_report_modes_have_distinct_input_requirements():
    assert required_report_fields("Overall prediction", "Astrology") == ("name", "date", "time", "place")
    assert required_report_fields("Details Report", "Numerology") == ("name", "date")
    assert required_report_fields("Details Report", "Palmistry") == ()


def test_overall_prediction_discloses_reflective_scope_in_all_languages():
    chart = {"strength_rows": []}
    for language, disclosure in (
        ("en", "not a guaranteed event"),
        ("bn", "নিশ্চিত ঘটনা"),
        ("hi", "निश्चित घटना"),
    ):
        report = build_overall_prediction(chart, {}, {}, [], language)
        assert disclosure in report
