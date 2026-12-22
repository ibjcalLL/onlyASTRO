"""Regression tests for the tracked-source integrity audit."""
import subprocess
from pathlib import Path

from tools.check_source_integrity import audit, conflict_marker_errors


def _git(root: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)


def _repo(tmp_path: Path, files: dict[str, str]) -> Path:
    root = tmp_path / "repo"
    root.mkdir()
    _git(root, "init", "-q")
    _git(root, "config", "user.email", "tests@example.invalid")
    _git(root, "config", "user.name", "Integrity Tests")
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    _git(root, "add", ".")
    return root


def test_conflict_marker_audit_detects_unresolved_and_diff3_blocks():
    unresolved = "<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> branch\n"
    diff3 = "<<<<<<< HEAD\nours\n||||||| base\nancestor\n=======\ntheirs\n>>>>>>> branch\n"
    assert "unresolved merge-conflict block" in conflict_marker_errors(Path("x.py"), unresolved)[0]
    assert "unresolved merge-conflict block" in conflict_marker_errors(Path("x.py"), diff3)[0]


def test_conflict_marker_audit_detects_orphaned_and_incomplete_markers():
    assert "orphaned merge-conflict end marker" in conflict_marker_errors(
        Path("x.py"), ">>>>>>> branch\n"
    )[0]
    assert "incomplete merge-conflict marker sequence" in conflict_marker_errors(
        Path("x.py"), "<<<<<<< HEAD\nours\n"
    )[0]


def test_markdown_horizontal_rules_are_not_reported_as_conflict_markers():
    assert conflict_marker_errors(Path("README.md"), "Heading\n=======\n") == []


def test_audit_reports_duplicate_module_and_class_definitions(tmp_path):
    root = _repo(tmp_path, {
        "duplicate.py": (
            "def build(): pass\ndef build(): pass\n"
            "class Report:\n    def render(self): pass\n"
            "    def render(self): pass\n"
        )
    })
    errors = audit(root)
    assert any("duplicate definition <module>.build" in item for item in errors)
    assert any("duplicate definition <module>.Report.render" in item for item in errors)


def test_audit_reports_duplicate_literal_dictionary_keys(tmp_path):
    root = _repo(tmp_path, {"duplicate.py": 'LABELS = {"en": "English", "en": "Duplicate"}\n'})
    assert any("duplicate dictionary key 'en'" in item for item in audit(root))


def test_audit_reports_python_syntax_errors(tmp_path):
    root = _repo(tmp_path, {"broken.py": "def broken(:\n    pass\n"})
    assert any("Python syntax error" in item for item in audit(root))


def test_audit_passes_clean_tracked_sources_and_ignores_binary_assets(tmp_path):
    root = _repo(tmp_path, {
        "clean.py": "def build():\n    return {'en': 'English'}\n",
        "README.md": "# Project\n\n=======\n",
        "assets/sample.bin": "binary-placeholder",
    })
    assert audit(root) == []


def test_audit_scans_large_tracked_text_files_without_size_cutoff(tmp_path):
    # A conflict block beyond the former 2 MiB cutoff must still be detected.
    large_text = "# padding\\n" * 300_000 + "<<<<<<< HEAD\\nours\\n=======\\ntheirs\\n>>>>>>> branch\\n"
    root = _repo(tmp_path, {"large_source.txt": large_text})
    assert any("unresolved merge-conflict block" in item for item in audit(root))
