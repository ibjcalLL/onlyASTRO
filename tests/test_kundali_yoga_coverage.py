from core.kundali_yoga_coverage import kundali_yoga_coverage

def test_yoga_coverage_does_not_claim_completeness():
    result=kundali_yoga_coverage()
    assert set(result["supported"])=={"Gaja-Kesari","Budha-Aditya","Guru-Mangala"}
    assert result["complete_catalogue"] is False
    assert result["unimplemented"]
    assert "not proof" in result["disclaimer"]
