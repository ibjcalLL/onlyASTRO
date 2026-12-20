import pytest
from core.horoscope_varga_comparison import compare_partner_vargas
def test_compares_d1_and_d9():
 r=compare_partner_vargas({"d1":{"moon":"Aries"},"d9":{}},{"d1":{"moon":"Aries"},"d9":{}})
 assert r["d1"]["comparisons"][1]["same_sign"] is True and r["d9"]["status"]=="assessed"
def test_missing_varga_not_assessed(): assert compare_partner_vargas({}, {})["d1"]["status"]=="not_assessed"
def test_invalid_chart_shape_rejected():
 with pytest.raises(ValueError): compare_partner_vargas({"d1":[]},{"d1":{}})
