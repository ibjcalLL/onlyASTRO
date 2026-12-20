from core.home_dashboard_contract import REQUIRED_BIRTH_FIELDS, birth_details_completion


def test_empty_form_reports_all_four_required_fields():
    result = birth_details_completion({})
    assert result == {"completed": 0, "total": 4, "missing": REQUIRED_BIRTH_FIELDS, "complete": False}


def test_whitespace_only_values_are_missing_and_input_is_not_mutated():
    values = {"Name": "  Mira  ", "Date": " ", "Time": "09:30", "Birthplace": "Kolkata"}
    original = dict(values)
    result = birth_details_completion(values)
    assert result["completed"] == 3
    assert result["missing"] == ("Date",)
    assert values == original


def test_complete_form_has_no_missing_fields():
    result = birth_details_completion({"Name": "Mira", "Date": "2000-01-01", "Time": "09:30", "Birthplace": "Kolkata"})
    assert result["complete"] is True
    assert result["missing"] == ()


def test_non_dictionary_input_is_rejected():
    try:
        birth_details_completion(None)
    except TypeError as exc:
        assert "dictionary" in str(exc)
    else:
        raise AssertionError("non-dictionary input must be rejected")
