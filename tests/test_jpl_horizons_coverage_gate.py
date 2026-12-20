import pytest

from core.jpl_horizons_validation import validate_horizons_coverage


def test_horizons_coverage_requires_every_body_and_minimum_epochs():
    reports = [
        {"body": "Sun", "epochs_checked": 3, "passed": True},
        {"body": "Moon", "epochs_checked": 4, "passed": True},
    ]
    result = validate_horizons_coverage(
        reports, required_bodies=("Sun", "Moon"), minimum_epochs_per_body=3
    )
    assert result["passed"] is True
    assert result["covered_bodies"] == ["Moon", "Sun"]


def test_horizons_coverage_reports_missing_insufficient_and_failed():
    reports = [
        {"body": "Sun", "epochs_checked": 2, "passed": True},
        {"body": "Moon", "epochs_checked": 3, "passed": False},
    ]
    result = validate_horizons_coverage(
        reports, required_bodies=("Sun", "Moon", "Mars")
    )
    assert result["passed"] is False
    assert result["missing_bodies"] == ["Mars"]
    assert result["insufficient_epoch_counts"] == {"Sun": 2}
    assert result["failed_bodies"] == ["Moon"]


def test_horizons_coverage_rejects_duplicate_or_unsupported_bodies():
    with pytest.raises(ValueError, match="Duplicate fixture"):
        validate_horizons_coverage([
            {"body": "Sun", "epochs_checked": 3, "passed": True},
            {"body": "Sun", "epochs_checked": 3, "passed": True},
        ])
    with pytest.raises(ValueError, match="Unsupported required"):
        validate_horizons_coverage([], required_bodies=("Earth",))


@pytest.mark.parametrize("value", [True, 0, -1, 1.5])
def test_horizons_coverage_rejects_invalid_minimum_epochs(value):
    with pytest.raises((TypeError, ValueError)):
        validate_horizons_coverage([], required_bodies=("Sun",), minimum_epochs_per_body=value)
