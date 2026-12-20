from core.kp_engine import _division_lords, NAK_SPAN


def test_kp_nakshatra_changes_at_exact_segment_boundary():
    before = _division_lords(NAK_SPAN - 1e-7, depth=1)
    after = _division_lords(NAK_SPAN, depth=1)
    assert before["nakshatra"] == "Ashwini"
    assert after["nakshatra"] == "Bharani"
    assert before["nakshatra_lord"] != after["nakshatra_lord"]


def test_kp_longitude_wraps_at_full_circle():
    assert _division_lords(0.0, depth=3) == _division_lords(360.0, depth=3)
