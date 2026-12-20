import pytest
from core.precision_ephemeris import utc_to_ut1_julian_day, utc_to_tt_julian_day, tt_to_utc_julian_day


def test_ut1_conversion_applies_explicit_dut1_seconds():
    jd = 2451545.0
    assert utc_to_ut1_julian_day(jd, dut1_seconds=0.5) == pytest.approx(jd + 0.5 / 86400.0)


def test_utc_tt_conversion_round_trips_with_dut1():
    jd = 2451545.0
    tt = utc_to_tt_julian_day(jd, dut1_seconds=0.25)
    assert tt_to_utc_julian_day(tt, dut1_seconds=0.25) == pytest.approx(jd, abs=2e-7)


def test_dut1_rejects_values_outside_physical_bound():
    with pytest.raises(ValueError): utc_to_ut1_julian_day(2451545.0, dut1_seconds=2.1)
