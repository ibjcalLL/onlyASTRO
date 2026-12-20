import pytest

from core.divisional_charts import calculate_divisional_charts, divisional_sign


def test_divisional_charts_include_ascendant_for_each_requested_varga():
    result = calculate_divisional_charts(
        {"Sun": 12.0, "Moon": 45.0},
        divisions=(1, 9, 10, 60),
        ascendant_longitude=123.456,
    )
    assert result["ascendant_charts"] == {
        "D1": divisional_sign(123.456, 1),
        "D9": divisional_sign(123.456, 9),
        "D10": divisional_sign(123.456, 10),
        "D60": divisional_sign(123.456, 60),
    }


def test_divisional_charts_without_ascendant_preserve_absence():
    result = calculate_divisional_charts({"Sun": 12.0}, divisions=(1, 9))
    assert result["ascendant_charts"] is None


@pytest.mark.parametrize("bad", [True, 9.0, "9", 8])
def test_divisional_chart_rejects_invalid_division_values(bad):
    with pytest.raises((TypeError, ValueError)):
        calculate_divisional_charts({"Sun": 12.0}, divisions=(bad,))


def test_divisional_chart_rejects_duplicate_or_empty_division_lists():
    with pytest.raises(ValueError, match="non-empty"):
        calculate_divisional_charts({"Sun": 12.0}, divisions=())
    with pytest.raises(ValueError, match="duplicates"):
        calculate_divisional_charts({"Sun": 12.0}, divisions=(1, 1))


def test_divisional_chart_rejects_empty_or_non_mapping_positions():
    with pytest.raises(ValueError, match="at least one"):
        calculate_divisional_charts({})
    with pytest.raises(TypeError, match="mapping"):
        calculate_divisional_charts([])
