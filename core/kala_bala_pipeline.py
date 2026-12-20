"""Assemble individual Bala calculator outputs into an auditable Kala ledger.

Partial results remain explicitly partial. The eight-factor aggregate is only
produced when all eight named factors are present under one convention.
"""
from core.kala_bala_factor_adapter import extract_factor_virupas
from core.kala_bala_ledger import FACTORS, PLANETS, aggregate_kala_bala

COMPONENTS = {
    "natonnata_bala": "Natonnata Bala",
    "paksha_bala": "Paksha Bala",
    "tribhaga_bala": "Tribhaga Bala",
    "varsha_bala": "Varsha Bala",
    "masa_bala": "Masa Bala",
    "vara_bala": "Vara Bala",
    "hora_bala": "Hora Bala",
    "ayana_bala": "Ayana Bala",
}


def assemble_kala_bala_calculations(
    calculations, *, require_provenance=False, require_factor_bounds=False
):
    """Validate supplied factor outputs and report completeness.

    Strict factor bounds require each individual factor value to be in the
    classical 0..60 virupa interval. This is an input-range gate, not proof
    that the caller used a correct traditional formula.
    """
    if not isinstance(calculations, dict):
        raise TypeError("calculations must be a mapping.")
    if not isinstance(require_provenance, bool):
        raise TypeError("require_provenance must be a boolean.")
    if not isinstance(require_factor_bounds, bool):
        raise TypeError("require_factor_bounds must be a boolean.")
    extra = set(calculations) - set(FACTORS)
    if extra:
        raise ValueError("unsupported Kala Bala factors: " + ", ".join(sorted(extra)))
    if not calculations:
        raise ValueError("at least one Kala Bala factor calculation is required.")

    extracted = {}
    provenance = {}
    conventions = set()
    for factor in FACTORS:
        if factor not in calculations:
            continue
        item = extract_factor_virupas(
            calculations[factor],
            expected_component=COMPONENTS[factor],
            factor_name=factor,
        )
        if require_provenance:
            missing_metadata = [key for key in ("formula_id", "source_reference", "input_provenance") if not item[key]]
            if missing_metadata:
                raise ValueError(f"{factor} is missing required provenance: " + ", ".join(missing_metadata))
        if require_factor_bounds:
            invalid_planets = [
                planet for planet, value in item["values"].items()
                if value < 0 or value > 60
            ]
            if invalid_planets:
                raise ValueError(
                    f"{factor} values must be within 0..60 virupas for: "
                    + ", ".join(invalid_planets)
                )
        extracted[factor] = item["values"]
        provenance[factor] = {
            "formula_id": item["formula_id"],
            "source_reference": item["source_reference"],
            "input_provenance": item["input_provenance"],
        }
        conventions.add(item["convention"])

    if len(conventions) != 1:
        raise ValueError("all supplied Kala Bala factors must use the same convention.")
    missing = [factor for factor in FACTORS if factor not in extracted]
    complete = not missing
    result = {
        "component": "Kala Bala",
        "status": "complete" if complete else "partial",
        "convention": next(iter(conventions)),
        "included_factors": [factor for factor in FACTORS if factor in extracted],
        "missing_factors": missing,
        "unit": "virupa",
        "factor_provenance": provenance,
        "planets": {
            planet: {factor: extracted[factor][planet] for factor in FACTORS if factor in extracted}
            for planet in PLANETS
        },
        "calculation_boundary": (
            "All eight calculator outputs validated; values are ready for aggregation."
            if complete else
            "Partial factor ledger only; missing factors are not treated as zero."
        ),
    }
    if complete:
        values = {
            planet: {factor: extracted[factor][planet] for factor in FACTORS}
            for planet in PLANETS
        }
        result["aggregate"] = aggregate_kala_bala(
            values, convention=result["convention"],
            require_factor_bounds=require_factor_bounds,
        )
    return result
