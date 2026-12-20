"""Regression tests for the official Census town/village workbook parser."""
import csv
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.build_india_birthplace_db import build_database, parse_directory


def make_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["State Name", "District Name", "Town/Village Code", "Town/Village Name"])
    for number in range(1001):
        writer.writerow([
            "West Bengal", "Kolkata",
            str(800001 + number) if number < 2 else str(100000 + number),
            f"Settlement {number}",
        ])
    return output.getvalue().encode("utf-8")


def make_workbook():
    output = io.BytesIO()
    headers = ["State Name", "District Name", "Town or Village Code", "Town or Village Name"]
    shared = headers + ["West Bengal", "Kolkata"]
    shared_xml = "<sst xmlns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'>" + "".join(
        "<si><t>" + value + "</t></si>" for value in shared
    ) + "</sst>"
    def cell(ref, value, shared_index=None):
        if shared_index is not None:
            return f'<c r="{ref}" t="s"><v>{shared_index}</v></c>'
        return f'<c r="{ref}" t="inlineStr"><is><t>{value}</t></is></c>'
    rows = []
    rows.append("<row r='1'>" + "".join(
        cell(f"{col}1", "", idx) for col, idx in zip("ABCD", range(4))
    ) + "</row>")
    for number in range(1001):
        rownum = number + 2
        rows.append(
            f"<row r='{rownum}'>"
            + cell(f"A{rownum}", "", 4)
            + cell(f"B{rownum}", "", 5)
            + cell(f"C{rownum}", str(800001 + number) if number < 2 else str(100000 + number))
            + cell(f"D{rownum}", f"Settlement {number}")
            + "</row>"
        )
    sheet_xml = (
        "<worksheet xmlns='http://schemas.openxmlformats.org/spreadsheetml/2006/main'>"
        "<sheetData>" + "".join(rows) + "</sheetData></worksheet>"
    )
    workbook_xml = (
        "<workbook xmlns='http://schemas.openxmlformats.org/spreadsheetml/2006/main' "
        "xmlns:r='http://schemas.openxmlformats.org/officeDocument/2006/relationships'>"
        "<sheets><sheet name='Directory' sheetId='1' r:id='rId1'/></sheets></workbook>"
    )
    rels_xml = (
        "<Relationships xmlns='http://schemas.openxmlformats.org/package/2006/relationships'>"
        "<Relationship Id='rId1' Target='worksheets/sheet1.xml' "
        "Type='http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet'/>"
        "</Relationships>"
    )
    with zipfile.ZipFile(output, "w") as archive:
        archive.writestr("xl/workbook.xml", workbook_xml)
        archive.writestr("xl/_rels/workbook.xml.rels", rels_xml)
        archive.writestr("xl/sharedStrings.xml", shared_xml)
        archive.writestr("xl/worksheets/sheet1.xml", sheet_xml)
    return output.getvalue()


class CensusBirthplaceBuilderTests(unittest.TestCase):
    def test_parser_extracts_settlements_and_classifies_towns(self):
        rows, digest = parse_directory(make_workbook())
        self.assertEqual(len(rows), 1001)
        self.assertEqual(len(digest), 64)
        by_name = {row[2]: row[3] for row in rows}
        self.assertEqual(by_name["Settlement 0"], "Town")
        self.assertEqual(by_name["Settlement 2"], "Village")

    def test_csv_mirror_parser_extracts_settlements(self):
        rows, digest = parse_directory(make_csv())
        self.assertEqual(len(rows), 1001)
        self.assertEqual(len(digest), 64)
        by_name = {row[2]: row[3] for row in rows}
        self.assertEqual(by_name["Settlement 0"], "Town")
        self.assertEqual(by_name["Settlement 2"], "Village")

    def test_builder_creates_valid_sqlite_database(self):
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "india_birthplaces.db"
            build_database(make_workbook(), target)
            import sqlite3
            with sqlite3.connect(target) as db:
                self.assertEqual(db.execute("PRAGMA integrity_check").fetchone()[0], "ok")
                self.assertEqual(
                    db.execute("SELECT COUNT(*) FROM settlements").fetchone()[0], 1001
                )
                self.assertEqual(
                    db.execute("SELECT place_type FROM settlements WHERE location_code='800001'").fetchone()[0],
                    "Town",
                )


if __name__ == "__main__":
    unittest.main()
