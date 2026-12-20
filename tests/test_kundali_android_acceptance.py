import pytest
from core.kundali_android_acceptance import kundali_android_acceptance,REQUIRED_CASES
def test_all_device_cases_must_pass():
    assert kundali_android_acceptance({c:"passed" for c in REQUIRED_CASES})["release_ready"]
def test_unrun_case_blocks_release():
    assert not kundali_android_acceptance({})["release_ready"]
def test_invalid_matrix_rejected():
    with pytest.raises(ValueError): kundali_android_acceptance(None)
