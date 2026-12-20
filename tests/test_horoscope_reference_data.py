import pytest
from core.horoscope_reference_data import ReferenceTable, validate_reference_table, compare_reference_tables

def test_unverified_table_is_not_eligible_for_final_score():
    result = validate_reference_table(ReferenceTable("nakshatra", "Tamil", "manual", "1", False))
    assert result["usable_for_final_score"] is False

def test_verified_table_retains_provenance():
    result = validate_reference_table(ReferenceTable("porutham", "Tamil", "edition X", "2025", True))
    assert result["source"] == "edition X" and result["usable_for_final_score"] is True

def test_missing_provenance_rejected():
    with pytest.raises(ValueError):
        validate_reference_table(ReferenceTable("x", "Tamil", "", "1"))

def test_cross_tradition_tables_are_not_compatible():
    a = ReferenceTable("x", "Tamil", "a", "1", True)
    b = ReferenceTable("x", "Kerala", "b", "1", True)
    assert compare_reference_tables(a, b)["compatible"] is False
