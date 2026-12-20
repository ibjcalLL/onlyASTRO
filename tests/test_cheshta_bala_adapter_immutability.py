from core.cheshta_bala_contract import PLANETS
from core.shadbala_cheshta_adapter import calculate_shadbala_with_cheshta_provenance


def test_external_cheshta_values_do_not_mutate_caller_component_inputs():
    other = {p: {k: 5.0 for k in ("sthana_bala", "dig_bala", "kala_bala",
                                    "naisargika_bala", "drik_bala")} for p in PLANETS}
    before = {p: dict(v) for p, v in other.items()}
    values = {p: 12.0 for p in PLANETS}
    calculate_shadbala_with_cheshta_provenance(
        other, values, convention="c", source_reference="s",
        calculation_method="m", motion_source_reference="ms",
    )
    assert other == before
