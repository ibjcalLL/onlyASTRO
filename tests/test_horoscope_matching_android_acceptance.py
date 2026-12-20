import pytest
from core.horoscope_matching_android_acceptance import CASES,evaluate_android_acceptance
def test_unrun_not_release_ready():
 r=evaluate_android_acceptance({}); assert r["total"]==len(CASES) and not r["release_ready"]
def test_all_passed_release_ready():
 r=evaluate_android_acceptance({k:"passed" for k in CASES}); assert r["release_ready"]
def test_invalid_status_rejected():
 with pytest.raises(ValueError): evaluate_android_acceptance({CASES[0]:"maybe"})
