#!/usr/bin/env python3
"""Fail CI on unresolved merge markers and Python name/key overwrites.

The audit is intentionally conservative: it checks tracked text files for a
complete three-part conflict-marker sequence, and Python ASTs for duplicate
names in the same module/class scope and duplicate literal string keys.
"""
from __future__ import annotations

import ast
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# Explicit text formats plus content-based UTF-8 detection cover source,
# configuration, documentation, manifests, and scripts without scanning
# binary assets such as fonts and images as text.
TEXT_SUFFIXES = {
    ".py", ".pyi", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".spec",
    ".json", ".json5", ".jsonl", ".md", ".rst", ".txt", ".sh", ".bash",
    ".zsh", ".html", ".htm", ".css", ".scss", ".sass", ".js", ".mjs",
    ".cjs", ".ts", ".tsx", ".jsx", ".xml", ".svg", ".gradle",
    ".properties", ".kt", ".java", ".sql", ".csv", ".tsv", ".env",
    ".gitignore", ".gitattributes",
}
MAX_TEXT_FILE_BYTES = 2 * 1024 * 1024


def tracked_files(root: Path = ROOT) -> list[Path]:
    result = subprocess.run(
        ["git", "ls-files", "-z"], cwd=root, check=True,
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    return [
        root / item.decode("utf-8", "surrogateescape")
        for item in result.stdout.split(b"\0") if item
    ]


def conflict_marker_errors(path: Path, text: str) -> list[str]:
    """Find unresolved Git conflict blocks, including diff3 base markers."""
    errors: list[str] = []
    state = 0
    start_line = 0
    for number, line in enumerate(text.splitlines(), 1):
        stripped = line.strip()
        if state == 0 and stripped.startswith("<<<<<<< "):
            state, start_line = 1, number
        elif state == 0 and stripped.startswith(">>>>>>> "):
            errors.append(f"{path}:{number}: orphaned merge-conflict end marker")
        elif state == 0 and stripped == "=======" and path.suffix.lower() != ".md":
            errors.append(f"{path}:{number}: orphaned merge-conflict separator")
        elif state == 1 and stripped.startswith("||||||| "):
            # Optional diff3 ancestor section; the separator still follows.
            continue
        elif state == 1 and stripped == "=======":
            state = 2
        elif state == 2 and stripped.startswith(">>>>>>> "):
            errors.append(f"{path}:{start_line}: unresolved merge-conflict block")
            state = 0
    if state:
        errors.append(f"{path}:{start_line}: incomplete merge-conflict marker sequence")
    return errors


class DuplicateDefinitionVisitor(ast.NodeVisitor):
    """Check only names that share one Python namespace."""

    def __init__(self, path: Path):
        self.path = path
        self.errors: list[str] = []

    def _check_scope(self, body: list[ast.stmt], scope: str) -> None:
        seen: dict[str, int] = {}
        for node in body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = node.name
                if name in seen:
                    self.errors.append(
                        f"{self.path}:{node.lineno}: duplicate definition {scope}.{name} "
                        f"(first defined on line {seen[name]})"
                    )
                else:
                    seen[name] = node.lineno
        for node in body:
            if isinstance(node, ast.ClassDef):
                self._check_scope(node.body, f"{scope}.{node.name}")

    def visit_Module(self, node: ast.Module) -> None:
        self._check_scope(node.body, "<module>")


class DuplicateLiteralKeyVisitor(ast.NodeVisitor):
    def __init__(self, path: Path):
        self.path = path
        self.errors: list[str] = []

    def visit_Dict(self, node: ast.Dict) -> None:
        seen: dict[str, int] = {}
        for key in node.keys:
            if isinstance(key, ast.Constant) and isinstance(key.value, str):
                if key.value in seen:
                    self.errors.append(
                        f"{self.path}:{key.lineno}: duplicate dictionary key "
                        f"{key.value!r} (first defined on line {seen[key.value]})"
                    )
                else:
                    seen[key.value] = key.lineno
        self.generic_visit(node)


def audit(root: Path = ROOT) -> list[str]:
    errors: list[str] = []
    for path in tracked_files(root):
        if not path.is_file() or path.stat().st_size > MAX_TEXT_FILE_BYTES:
            continue
        # Include extensionless and uncommon text files too. UTF-8 decoding
        # plus a NUL-byte guard excludes binary data without relying on suffix.
        try:
            raw = path.read_bytes()
            if b"\0" in raw:
                continue
            content = raw.decode("utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        errors.extend(conflict_marker_errors(path.relative_to(root), content))
        if path.suffix.lower() == ".py":
            try:
                tree = ast.parse(content, filename=str(path.relative_to(root)))
            except SyntaxError as exc:
                errors.append(
                    f"{path.relative_to(root)}:{exc.lineno or 1}: Python syntax error: {exc.msg}"
                )
                continue
            definitions = DuplicateDefinitionVisitor(path.relative_to(root))
            definitions.visit(tree)
            errors.extend(definitions.errors)
            keys = DuplicateLiteralKeyVisitor(path.relative_to(root))
            keys.visit(tree)
            errors.extend(keys.errors)
    return errors


def main() -> int:
    errors = audit()
    if errors:
        print("Source-integrity audit failed:")
        print("\n".join(f" - {error}" for error in errors))
        return 1
    print("Source-integrity audit passed: tracked text files and Python namespaces are clean.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
