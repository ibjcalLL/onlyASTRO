from pathlib import Path

from scripts.check_merge_conflicts import find_conflict_markers


def test_detects_all_standard_conflict_marker_families(tmp_path: Path) -> None:
    sample = tmp_path / "sample.py"
    sample.write_text(
        "safe = True\n"
        "<<<<<<< HEAD\n"
        "left = 1\n"
        "=======\n"
        "right = 2\n"
        ">>>>>>> incoming\n"
        "||||||| common ancestor\n",
        encoding="utf-8",
    )

    assert find_conflict_markers(tmp_path, ["sample.py"]) == [
        ("sample.py", 2),
        ("sample.py", 4),
        ("sample.py", 6),
        ("sample.py", 7),
    ]


def test_ignores_indented_non_marker_text_and_binary_assets(tmp_path: Path) -> None:
    text_file = tmp_path / "notes.txt"
    text_file.write_text(
        "This explanation mentions <<<<<<< as prose.\n"
        "    ======= is not a standalone marker.\n",
        encoding="utf-8",
    )
    binary_file = tmp_path / "font.bin"
    binary_file.write_bytes(b"\x00<<<<<<< HEAD")

    assert find_conflict_markers(tmp_path, ["notes.txt", "font.bin"]) == []


def test_reports_line_numbers_and_multiple_files(tmp_path: Path) -> None:
    first = tmp_path / "one.py"
    second = tmp_path / "two.py"
    first.write_text("ok\n>>>>>>> branch\n", encoding="utf-8")
    second.write_text("<<<<<<< other\n", encoding="utf-8")

    assert find_conflict_markers(tmp_path, ["one.py", "two.py"]) == [
        ("one.py", 2),
        ("two.py", 1),
    ]
