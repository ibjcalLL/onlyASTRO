#!/usr/bin/env python3
"""Fail when unresolved Git merge-conflict markers exist in tracked text files."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Iterable

_MARKER_PREFIXES = (b"<<<<<<<", b"=======", b">>>>>>>", b"|||||||")


def find_conflict_markers(root: Path, paths: Iterable[str]) -> list[tuple[str, int]]:
    """Return (relative path, one-based line) for conflict-marker lines."""
    findings: list[tuple[str, int]] = []
    for relative in paths:
        path = root / relative
        try:
            content = path.read_bytes()
        except OSError:
            continue
        # Skip binary assets (fonts, images, APKs, etc.).
        if b"\x00" in content:
            continue
        try:
            lines = content.decode("utf-8").splitlines()
        except UnicodeDecodeError:
            continue
        for line_number, line in enumerate(lines, start=1):
            candidate = line.lstrip().encode("utf-8")
            if any(
                candidate.startswith(prefix)
                and (len(candidate) == len(prefix) or candidate[len(prefix):len(prefix) + 1] in b" \t")
                for prefix in _MARKER_PREFIXES
            ):
                findings.append((relative, line_number))
    return findings


def tracked_paths(root: Path) -> list[str]:
    result = subprocess.run(
        ["git", "ls-files", "-z"],
        cwd=root,
        check=True,
        stdout=subprocess.PIPE,
    )
    return [item.decode("utf-8") for item in result.stdout.split(b"\x00") if item]


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    findings = find_conflict_markers(root, tracked_paths(root))
    if findings:
        for relative, line_number in findings:
            print(f"{relative}:{line_number}: unresolved merge-conflict marker")
        print(f"Found {len(findings)} unresolved merge-conflict marker line(s).", file=sys.stderr)
        return 1
    print("Merge-conflict marker check passed for tracked UTF-8 text files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
