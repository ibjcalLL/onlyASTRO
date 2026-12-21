"""Chart-level integration of existing Shadbala component calculators.

The orchestrator only reports a six-component result when every component is
present and validated. Formula gaps remain explicit: Kala factor calculators,
Cheshta values and signed Drik results are supplied by their respective
upstream layers and are not invented here.
"""
from core.kala_bala_pipeline import assemble_kala_bala_calculations
from core.shadbala_engine import (
    calculate_dig_bala_from_bhava_midpoints,
    calculate_naisargika_bala,
    calculate_sthana_bala,
)
from core.shadbala_cheshta_adapter import calculate_shadbala_with_cheshta_provenance


def calculate_integrated_shadbala(
    planetary_longitudes,
    ascendant_longitude,
    bhava_midpoints,
    varga_classifications,
    kala_factor_calculations,
    cheshta_bala_inputs,
    signed_drik_result,
    *,
    cheshta_convention,
    cheshta_source_reference,
    cheshta_calculation_method,
    cheshta_motion_source_reference,
):
    """Calculate a six-component ledger from validated upstream outputs.

    Kala factor payloads must contain all eight named factors and provenance.
    Cheshta values are caller-calculated and provenance-tagged. Drik values
    must be the output of the signed Drik aggregation contract.
    """
    sthana = calculate_sthana_bala(
        planetary_longitudes, ascendant_longitude, varga_classifications
    )
    dig = calculate_dig_bala_from_bhava_midpoints(
        planetary_longitudes, bhava_midpoints
    )
    kala = assemble_kala_bala_calculations(
        kala_factor_calculations,
        require_provenance=True,
        require_factor_bounds=True,
    )
    if kala["status"] != "complete" or "aggregate" not in kala:
        raise ValueError("A complete eight-factor Kala Bala ledger is required.")

    naisargika = calculate_naisargika_bala()
    kala_totals = kala["aggregate"]["planets"]
    component_inputs = {}
    for planet in planetary_longitudes:
        if planet not in kala_totals or planet not in sthana["planets"]:
            raise ValueError("All seven classical planets must be supplied consistently.")
        component_inputs[planet] = {
            "sthana_bala": sthana["planets"][planet]["total_virupas"],
            "dig_bala": dig[planet]["virupas"],
            "kala_bala": kala_totals[planet]["total_virupas"],
            "naisargika_bala": naisargika[planet]["virupas"],
            "drik_bala": signed_drik_result["planets"][planet]["drik_bala_virupas"],
        }

    result = calculate_shadbala_with_cheshta_provenance(
        component_inputs,
        cheshta_bala_inputs,
        convention=cheshta_convention,
        source_reference=cheshta_source_reference,
        calculation_method=cheshta_calculation_method,
        motion_source_reference=cheshta_motion_source_reference,
    )
    result["integration_status"] = "complete_for_validated_upstream_component_outputs"
    result["component_calculation_sources"] = {
        "sthana_bala": "core.shadbala_engine.calculate_sthana_bala",
        "dig_bala": "core.shadbala_engine.calculate_dig_bala_from_bhava_midpoints",
        "kala_bala": "core.kala_bala_pipeline.assemble_kala_bala_calculations",
        "naisargika_bala": "core.shadbala_engine.calculate_naisargika_bala",
        "cheshta_bala": "caller-calculated values with retained provenance",
        "drik_bala": "caller-supplied signed Drik aggregation result",
    }
    result["limitations"].extend([
        "The eight Kala factor formulas must be independently implemented and validated upstream.",
        "Cheshta Bala is provenance-validated caller input; no planetary-speed formula is implemented by this orchestrator.",
        "Drik Bala is accepted from the signed aggregation layer; aspect weighting and benefic/malefic classification remain upstream policy.",
        "Saptavargaja dignity classifications are supplied inputs, not inferred from divisional placements.",
    ])
    return result
