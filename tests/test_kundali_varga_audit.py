from core.kundali_varga_audit import audit_kundali_vargas

def sample():
    planets=("Sun","Moon","Mars","Mercury","Jupiter","Venus","Saturn")
    signs=("Aries","Taurus","Gemini","Cancer","Leo","Virgo","Libra")
    return {"positions":dict(zip(planets,[1.,31.,61.,91.,121.,151.,181.])),
            "systems":{"Vedic Navamsa (D9)":{"planetary_signs":dict(zip(planets,signs))}}}

def test_complete_d1_d9_passes():
    assert audit_kundali_vargas(sample())["valid"]

def test_missing_d9_planet_fails():
    data=sample(); del data["systems"]["Vedic Navamsa (D9)"]["planetary_signs"]["Moon"]
    result=audit_kundali_vargas(data)
    assert not result["valid"] and any("D9 Moon" in e for e in result["errors"])
