from core.jaimini_engine import chara_karakas


def test_eight_karaka_mode_uses_reverse_within_sign_degree_for_rahu():
    positions = {"Sun": 5.0, "Moon": 35.0, "Mars": 65.0, "Mercury": 95.0,
                 "Jupiter": 125.0, "Venus": 155.0, "Saturn": 185.0, "Rahu": 211.0}
    rows = chara_karakas(positions, include_rahu=True)
    rahu = next(row for row in rows if row["planet"] == "Rahu")
    assert rahu["degree_in_sign"] == 29.0
    assert rows[0]["planet"] == "Rahu"


def test_seven_karaka_mode_excludes_rahu():
    positions = {"Sun": 5.0, "Moon": 35.0, "Mars": 65.0, "Mercury": 95.0,
                 "Jupiter": 125.0, "Venus": 155.0, "Saturn": 185.0}
    assert len(chara_karakas(positions, include_rahu=False)) == 7
