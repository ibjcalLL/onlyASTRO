from core.remedy_catalog import YANTRAS, MANTRAS


def test_remedy_catalogue_keeps_esoteric_practices_lineage_bounded():
    bagalamukhi = next(item for item in YANTRAS if item["name"] == "Bagalamukhi Yantra")
    assert "qualified" in bagalamukhi["process"].lower()
    assert "harmful" in bagalamukhi["process"].lower()
    assert all(item["purpose"] and item["use"] and item["process"] for item in YANTRAS)
    assert all(item["sanskrit"] and item["bengali"] and item["hindi"] and item["roman"] for item in MANTRAS)
