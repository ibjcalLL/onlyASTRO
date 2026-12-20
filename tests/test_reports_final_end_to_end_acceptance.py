from core.report_modes import build_overall_prediction
from core.report_accessibility import build_accessible_text
from core.report_export_manifest import build_export_manifest
from core.report_history_store import save_history, load_history


def test_report_text_companion_manifest_and_history_work_together(tmp_path):
    chart = {"strength_rows": [
        {"planet": "Jupiter", "sign": "Cancer", "house": 9, "score": 2}
    ]}
    report = build_overall_prediction(chart, {"Pythagorean": {"life_path": 2}}, {}, [], "en")
    companion = build_accessible_text(report, {"title": "JyotiSangam report"}, "en")
    assert "OVERALL LIFE OUTLOOK" in companion

    artifact = tmp_path / "report.pdf"
    artifact.write_bytes(b"%PDF-1.4\nsynthetic test fixture\n%%EOF")
    manifest = build_export_manifest(artifact, {"title": "JyotiSangam report"}, "en")
    assert manifest["valid_container"] if "valid_container" in manifest else manifest["sha256"]

    history = tmp_path / "history.json"
    save_history(history, [{"name": "Test", "date": "2026-12-21", "text": report}])
    assert load_history(history)[0]["text"] == report
