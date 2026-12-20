"""Tests for the repository source-integrity audit."""
import ast
import unittest
from pathlib import Path

from tools.check_source_integrity import (
    DuplicateDefinitionVisitor,
    DuplicateLiteralKeyVisitor,
    conflict_marker_errors,
)


class SourceIntegrityTests(unittest.TestCase):
    def test_detects_complete_merge_conflict_block(self):
        content = "before\n<<<<<<< HEAD\na\n=======\nb\n>>>>>>> branch\nafter\n"
        self.assertEqual(len(conflict_marker_errors(Path("sample.py"), content)), 1)

    def test_detects_orphaned_conflict_end_marker(self):
        errors = conflict_marker_errors(
            Path("sample.py"), "valid line\n>>>>>>> stale-branch\n"
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("orphaned merge-conflict end marker", errors[0])

    def test_detects_diff3_conflict_marker_sequence(self):
        content = (
            "common\n<<<<<<< ours\nours\n||||||| base\nbase\n"
            "=======\ntheirs\n>>>>>>> theirs\n"
        )
        self.assertEqual(len(conflict_marker_errors(Path("sample.py"), content)), 1)

    def test_detects_incomplete_conflict_block(self):
        content = "before\n<<<<<<< HEAD\nours\n"
        self.assertIn(
            "incomplete merge-conflict marker sequence",
            conflict_marker_errors(Path("sample.py"), content)[0],
        )

    def test_detects_orphaned_conflict_separator_in_source_file(self):
        errors = conflict_marker_errors(Path("sample.py"), "valid line\n=======\n")
        self.assertEqual(len(errors), 1)
        self.assertIn("orphaned merge-conflict separator", errors[0])

    def test_ignores_unrelated_horizontal_rule(self):
        self.assertEqual(
            conflict_marker_errors(Path("sample.md"), "heading\n=======\ntext\n"),
            [],
        )

    def test_detects_duplicate_module_and_class_definitions(self):
        tree = ast.parse(
            "def build(): pass\ndef build(): pass\n"
            "class A:\n def run(self): pass\n def run(self): pass\n"
        )
        visitor = DuplicateDefinitionVisitor(Path("sample.py"))
        visitor.visit(tree)
        self.assertEqual(len(visitor.errors), 2)

    def test_detects_duplicate_literal_dictionary_keys(self):
        tree = ast.parse("CONFIG = {'label': 'one', 'label': 'two'}")
        visitor = DuplicateLiteralKeyVisitor(Path("sample.py"))
        visitor.visit(tree)
        self.assertEqual(len(visitor.errors), 1)


if __name__ == "__main__":
    unittest.main()
