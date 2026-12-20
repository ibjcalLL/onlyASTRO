"""Regression tests for the dedicated Yantra and Mantra catalogue."""
from core.remedy_catalog import EXHAUSTIVE_MANTRA_TYPES, MANTRAS, YANTRAS
from core.yantra_diagrams import YANTRA_DIAGRAMS


def test_remedy_catalog_has_twelve_yantras_and_twelve_classification_rows():
    assert len(YANTRAS) == 12
    assert len(EXHAUSTIVE_MANTRA_TYPES) == 12


def test_every_yantra_has_a_distinct_geometric_study_diagram():
    assert len(YANTRA_DIAGRAMS) == 12
    assert {item["name"] for item in YANTRAS} == set(YANTRA_DIAGRAMS)
    assert all(len(diagram.splitlines()) >= 3 for diagram in YANTRA_DIAGRAMS.values())


def test_every_mantra_has_four_script_presentations_and_guidance():
    assert len(MANTRAS) == 17
    for mantra in MANTRAS:
        for field in ("sanskrit", "bengali", "hindi", "roman",
                      "purpose", "use", "process"):
            assert mantra.get(field), (mantra["name"], field)


def test_mantra_classification_covers_three_streams_and_four_purposes():
    categories = {row["category"] for row in EXHAUSTIVE_MANTRA_TYPES}
    purposes = {row["purpose"] for row in EXHAUSTIVE_MANTRA_TYPES}
    assert len(categories) == 3
    assert len(purposes) == 4
