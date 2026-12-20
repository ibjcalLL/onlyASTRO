import math
import pytest

from core.precision_ephemeris import (
    utc_to_ut1_julian_day,
    utc_to_tt_julian_day,
    tt_to_utc_julian_day,
)


def test_utc_to_ut1_applies_explicit_dut1_seconds():
    utc = 2451545.0
    ut1 = utc_to_ut1_julian_day(utc, dut1_seconds=0.5)
    assert math.isclose((ut1 - utc) * 86400.0, 0.5, abs_tol=1e-5)


def test_dut1_aware_utc_tt_round_trip():
    utc = 2460676.5
    tt = utc_to_tt_julian_day(utc, dut1_seconds=-0.35)
    recovered = tt_to_utc_julian_day(tt, dut1_seconds=-0.35)
    assert math.isclose(recovered, utc, abs_tol=1e-8)


@pytest.mark.parametrize("bad", [True, "0.1", float("nan"), float("inf"), 2.1, -2.1])
def test_dut1_rejects_invalid_or_out_of_range_values(bad):
    with pytest.raises((TypeError, ValueError)):
        utc_to_ut1_julian_day(2451545.0, dut1_seconds=bad)


def test_default_zero_dut1_preserves_legacy_conversion():
    utc = 2451545.0
    assert utc_to_tt_julian_day(utc) == utc_to_tt_julian_day(utc, dut1_seconds=0.0)
