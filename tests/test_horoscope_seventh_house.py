import pytest
from core.horoscope_seventh_house import summarize_seventh_house,compare_seventh_houses
def test_missing_factors_reported():
 r=summarize_seventh_house({"seventh_house":"Libra"}); assert set(r["missing_inputs"])=={"seventh_lord","venus"}
def test_complete_inputs_assessed(): assert summarize_seventh_house({"seventh_house":"Libra","seventh_lord":"Venus","venus":"Taurus"})["status"]=="assessed"
def test_no_joint_verdict(): assert compare_seventh_houses({}, {})["joint_verdict"]=="not_generated_by_structural_comparison"
