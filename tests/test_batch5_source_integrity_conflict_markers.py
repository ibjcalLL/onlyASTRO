from pathlib import Path
from tools.check_source_integrity import conflict_marker_errors

def test_conflict_marker_scanner_detects_merge_block():
    source="<<<<<<< HEAD\nours\n=======\ntheirs\n>>>>>>> branch\n"
    errors=conflict_marker_errors(Path("sample.py"),source)
    assert errors
    assert any("unresolved merge-conflict block" in item for item in errors)

def test_conflict_marker_scanner_ignores_markdown_heading_rule():
    assert conflict_marker_errors(Path("README.md"),"Heading\n=======\n")==[]
