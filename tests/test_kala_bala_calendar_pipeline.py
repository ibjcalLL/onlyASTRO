from core.kala_bala_pipeline import assemble_kala_bala_calculations
from core.masa_bala import calculate_masa_bala
from core.varsha_bala import calculate_varsha_bala
from core.kala_bala_ledger import PLANETS


def test_varsha_and_masa_outputs_flow_into_partial_kala_ledger():
    convention = "named calendar tradition"
    result = assemble_kala_bala_calculations({
        "varsha_bala": calculate_varsha_bala("Sun", convention=convention),
        "masa_bala": calculate_masa_bala("Moon", convention=convention),
    })
    assert result["status"] == "partial"
    assert result["planets"]["Sun"]["varsha_bala"] == 60.0
    assert result["planets"]["Moon"]["masa_bala"] == 60.0
    assert all("ayana_bala" not in result["planets"][p] for p in PLANETS)
    assert "aggregate" not in result


def test_calendar_factors_can_complete_pipeline_only_with_all_other_factors():
    from core.hora_bala import calculate_hora_bala
    from core.natonnata_bala import calculate_natonnata_bala
    from core.paksha_bala import calculate_paksha_bala
    from core.tribhaga_bala import calculate_tribhaga_bala
    from core.vara_bala import calculate_vara_bala

    convention = "named calendar tradition"
    calculations = {
        "natonnata_bala": calculate_natonnata_bala(12, convention=convention),
        "paksha_bala": calculate_paksha_bala(
            90, {planet: planet in {"Sun", "Moon", "Mercury", "Jupiter", "Venus"} for planet in PLANETS},
            convention=convention,
        ),
        "tribhaga_bala": calculate_tribhaga_bala("Sun", convention=convention),
        "varsha_bala": calculate_varsha_bala("Sun", convention=convention),
        "masa_bala": calculate_masa_bala("Moon", convention=convention),
        "vara_bala": calculate_vara_bala("Mars", convention=convention),
        "hora_bala": calculate_hora_bala("Mercury", convention=convention),
        # Ayana Bala remains intentionally absent until its tradition-specific
        # declination formula and reference fixtures are established.
    }
    result = assemble_kala_bala_calculations(calculations)
    assert result["status"] == "partial"
    assert result["missing_factors"] == ["ayana_bala"]
    assert "aggregate" not in result
