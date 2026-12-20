from core.native_numerology import (
    hebrew_gematria, greek_isopsephy, katapayadi_value,
    numerology_specific_remedies,
)


def test_native_script_guidance_is_non_prescriptive_and_system_scoped():
    results = numerology_specific_remedies({
        "hebrew": hebrew_gematria("אבג"),
        "greek": greek_isopsephy("ΑΒΓ"),
        "indic": katapayadi_value("কখগ", "bengali"),
    })
    assert {item["system"] for item in results} == {
        "Hebrew Gematria", "Greek Isopsephy", "Katapayadi (Bengali)"
    }
    assert all("No gemstone" in item["caution"] for item in results)
    assert all(item["basis"] == "native-script calculation" for item in results)


def test_unknown_or_boolean_values_do_not_generate_guidance():
    assert numerology_specific_remedies({
        "unknown": {"system": "Unknown", "total": 12},
        "bad": {"system": "Hebrew Gematria", "total": True},
    }) == []
