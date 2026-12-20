import pytest

from core.ephemeris_epoch_audit import validate_ephemeris_epoch_set


def test_accepts_explicit_ordered_tt_epochs():
    result = validate_ephemeris_epoch_set(
        [2451545.0, 2451546.0],
        time_scale="TT",
        centre="Earth geocentre",
        coordinate_kind="apparent_geocentric",
    )
    assert result["epoch_count"] == 2
    assert result["validated"]


def test_rejects_mixed_or_ambiguous_metadata():
    with pytest.raises(ValueError):
        validate_ephemeris_epoch_set([2451545], time_scale="LOCAL", centre="Earth", coordinate_kind="apparent_geocentric")
    with pytest.raises(ValueError):
        validate_ephemeris_epoch_set([2451545], time_scale="TT", centre="", coordinate_kind="apparent_geocentric")
    with pytest.raises(ValueError):
        validate_ephemeris_epoch_set([2451545], time_scale="TT", centre="Earth", coordinate_kind="unknown")


def test_rejects_duplicate_or_nonfinite_epochs():
    args = {"time_scale": "TT", "centre": "Earth", "coordinate_kind": "apparent_geocentric"}
    with pytest.raises(ValueError):
        validate_ephemeris_epoch_set([2451545, 2451545], **args)
    with pytest.raises(ValueError):
        validate_ephemeris_epoch_set([float("inf")], **args)
