import hashlib
from core.report_export_manifest import build_export_manifest, write_export_manifest


def test_export_manifest_digest_matches_exact_artifact_bytes(tmp_path):
    artifact = tmp_path / "report.pdf"
    artifact.write_bytes(b"%PDF-1.4\nJyotiSangam\n%%EOF")
    manifest = build_export_manifest(artifact, {"title": "Forecast"}, "en")
    assert manifest["sha256"] == hashlib.sha256(artifact.read_bytes()).hexdigest()
    assert manifest["size_bytes"] == artifact.stat().st_size
    assert manifest["file_name"] == "report.pdf"


def test_manifest_preserves_bengali_metadata(tmp_path):
    artifact = tmp_path / "report.pdf"
    artifact.write_bytes(b"pdf")
    manifest = build_export_manifest(artifact, {"title": "বাংলা প্রতিবেদন"}, "bn")
    assert manifest["metadata"]["title"] == "বাংলা প্রতিবেদন"
    target = tmp_path / "report.json"
    write_export_manifest(target, manifest)
    assert "বাংলা প্রতিবেদন" in target.read_text(encoding="utf-8")
