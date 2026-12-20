import hashlib
import json
import pytest

from core.report_export_manifest import build_export_manifest, write_export_manifest


def test_manifest_records_sha256_size_and_native_language(tmp_path):
    artifact = tmp_path / "report.pdf"
    artifact.write_bytes(b"%PDF-1.4 sample")
    manifest = build_export_manifest(artifact, {"title": "বাংলা প্রতিবেদন"}, "bn")
    assert manifest["sha256"] == hashlib.sha256(artifact.read_bytes()).hexdigest()
    assert manifest["size_bytes"] == artifact.stat().st_size
    assert manifest["language"] == "bn"
    assert manifest["metadata"]["title"] == "বাংলা প্রতিবেদন"


def test_manifest_rejects_missing_artifact_and_invalid_metadata(tmp_path):
    with pytest.raises(ValueError):
        build_export_manifest(tmp_path / "missing.pdf")
    artifact = tmp_path / "report.pdf"
    artifact.write_bytes(b"pdf")
    with pytest.raises(TypeError):
        build_export_manifest(artifact, [])


def test_manifest_write_is_valid_json(tmp_path):
    path = tmp_path / "report.pdf.json"
    manifest = {"schema_version": 1, "sha256": "abc"}
    write_export_manifest(path, manifest)
    assert json.loads(path.read_text(encoding="utf-8")) == manifest
