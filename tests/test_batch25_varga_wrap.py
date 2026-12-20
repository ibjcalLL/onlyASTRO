from core.divisional_charts import divisional_sign


def test_divisional_sign_normalizes_equivalent_longitudes():
    for division in (1, 2, 3, 7, 9, 10, 12, 16, 20, 24, 27, 30, 40, 45, 60):
        assert divisional_sign(0.0, division) == divisional_sign(360.0, division)
        assert divisional_sign(-30.0, division) == divisional_sign(330.0, division)
