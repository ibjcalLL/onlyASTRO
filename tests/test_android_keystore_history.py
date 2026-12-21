import json
from pathlib import Path
import core.report_history_store as store
from core.privacy_lifecycle import best_effort_secure_delete, delete_exported_reports


def test_android_history_is_encrypted_and_round_trips(tmp_path, monkeypatch):
    key = b"test-only-secret"
    monkeypatch.setattr(store, "_is_android", lambda: True)
    monkeypatch.setattr("core.android_keystore.encrypt",
        lambda raw: b"JSGH1\\n" + bytes(a ^ key[i % len(key)] for i, a in enumerate(raw)))
    monkeypatch.setattr("core.android_keystore.decrypt",
        lambda raw: bytes(a ^ key[i % len(key)] for i, a in enumerate(raw[6:])))
    path = tmp_path / "history.json"
    records = [{"name": "Test", "date": "2026-12-21", "text": "private report"}]
    store.save_history(path, records)
    raw = path.read_bytes()
    assert raw.startswith(b"JSGH1\\n")
    assert b"private report" not in raw
    assert store.load_history(path) == records


def test_android_history_fails_closed_when_keystore_unavailable(tmp_path, monkeypatch):
    monkeypatch.setattr(store, "_is_android", lambda: True)
    def fail(_raw):
        raise RuntimeError("Keystore unavailable")
    monkeypatch.setattr("core.android_keystore.encrypt", fail)
    import pytest
    with pytest.raises(RuntimeError):
        store.save_history(tmp_path / "history.json", [{"name":"A","date":"x","text":"secret"}])


def test_secure_delete_unlinks_regular_file(tmp_path):
    path = tmp_path / "private.pdf"
    path.write_bytes(b"private contents")
    assert best_effort_secure_delete(path) is True
    assert not path.exists()


def test_secure_delete_refuses_symlink(tmp_path):
    import pytest
    target = tmp_path / "target"
    target.write_bytes(b"keep")
    link = tmp_path / "link"
    link.symlink_to(target)
    with pytest.raises(ValueError):
        best_effort_secure_delete(link)
    assert target.read_bytes() == b"keep"


def test_report_delete_uses_best_effort_secure_delete(tmp_path):
    folder = tmp_path / "reports"
    folder.mkdir()
    path = folder / "JyotiSangam_test_20261221.pdf"
    path.write_bytes(b"%PDF test")
    assert delete_exported_reports(tmp_path) == 1
    assert not path.exists()
