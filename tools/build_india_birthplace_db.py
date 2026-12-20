#!/usr/bin/env python3
"""Build a town/village birthplace index from the official Census 2011 directory.

Source: Office of the Registrar General & Census Commissioner, India.
The Census 2011 location directory is a historical baseline, not a live
administrative-boundary feed. Never substitute post-office names for places.
"""
import hashlib
import io
import os
import sqlite3
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

SOURCE_URLS = (
    "https://censusindia.mha.gov.in/nada/index.php/catalog/42648/download/46323/PC11_TV_DIR.xlsx",
    "https://censusindia.gov.in/nada/index.php/catalog/42648/download/46323/PC11_TV_DIR.xlsx",
)
SOURCE_URL = SOURCE_URLS[0]
OUTPUT = Path("assets/db/india_birthplaces.db")
MAX_BYTES = 20 * 1024 * 1024
NS = {
    "a": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def _text(value):
    return " ".join(str(value or "").strip().split())


def _norm(value):
    return "".join(ch.lower() for ch in _text(value) if ch.isalnum())


def _xlsx_rows(raw):
    """Read the first worksheet using only the Python standard library."""
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        workbook = ET.fromstring(archive.read("xl/workbook.xml"))
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        first = workbook.find("a:sheets/a:sheet", NS)
        if first is None:
            raise ValueError("Census workbook contains no worksheets.")
        rid = first.attrib["{" + NS["r"] + "}id"]
        target = next((x.attrib["Target"] for x in rels
                       if x.attrib.get("Id") == rid), None)
        if not target:
            raise ValueError("Census workbook worksheet relationship is missing.")
        sheet_path = target.lstrip("/") if target.startswith("/") else "xl/" + target
        shared = []
        if "xl/sharedStrings.xml" in archive.namelist():
            root = ET.fromstring(archive.read("xl/sharedStrings.xml"))
            for item in root.findall("a:si", NS):
                shared.append("".join(t.text or "" for t in item.findall(".//a:t", NS)))
        sheet = ET.fromstring(archive.read(sheet_path))
        for row in sheet.findall(".//a:sheetData/a:row", NS):
            values = []
            for cell in row.findall("a:c", NS):
                ref = cell.attrib.get("r", "")
                col = 0
                for char in ref:
                    if char.isalpha():
                        col = col * 26 + ord(char.upper()) - 64
                    else:
                        break
                while len(values) < col:
                    values.append("")
                value = cell.find("a:v", NS)
                result = value.text if value is not None else ""
                if cell.attrib.get("t") == "s" and result:
                    result = shared[int(result)]
                elif cell.attrib.get("t") == "inlineStr":
                    result = "".join(t.text or "" for t in cell.findall(".//a:t", NS))
                values[col - 1] = result
            yield values


def _find_column(headers, aliases):
    normalized = {_norm(value): i for i, value in enumerate(headers)}
    for alias in aliases:
        if _norm(alias) in normalized:
            return normalized[_norm(alias)]
    return None


def parse_directory(raw):
    digest = hashlib.sha256(raw).hexdigest()
    rows = list(_xlsx_rows(raw))
    if len(rows) < 2:
        raise SystemExit("Census location directory is empty.")
    header_row = None
    columns = None
    aliases = {
        "state": ("State Name", "State/UT Name", "State / UT Name", "State/Union Territory Name"),
        "district": ("District Name", "District"),
        "place": ("Town or Village Name", "Town/Village Name", "Town or Village", "Village/Town Name", "Town/Village"),
        "code": ("Town or Village Code", "Town/Village Code", "Village/Town Code", "Location Code"),
    }
    for index, row in enumerate(rows[:30]):
        candidate = {key: _find_column(row, names) for key, names in aliases.items()}
        if all(candidate[key] is not None for key in ("state", "district", "place")):
            header_row, columns = index, candidate
            break
    if columns is None:
        raise SystemExit("Unrecognized Census workbook layout; refusing to build an incomplete birthplace list.")
    result = set()
    for row in rows[header_row + 1:]:
        def get(key):
            idx = columns[key]
            return _text(row[idx] if idx < len(row) else "")
        state, district, place = get("state"), get("district"), get("place")
        if not state or not district or not place:
            continue
        code = get("code") if columns["code"] is not None else ""
        kind = "Town" if code.isdigit() and 800001 <= int(code) <= 899999 else "Village"
        result.add((state, district, place, kind, code))
    if len(result) < 1000:
        raise SystemExit(f"Census directory appears incomplete ({len(result)} places); refusing to build.")
    return sorted(result), digest


def build_database(raw, output=OUTPUT):
    rows, digest = parse_directory(raw)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(output.name + ".tmp")
    if temp.exists():
        temp.unlink()
    try:
        with sqlite3.connect(temp) as db:
            db.execute("""CREATE TABLE settlements (
                state_name TEXT NOT NULL, district_name TEXT NOT NULL,
                place_name TEXT NOT NULL, place_type TEXT NOT NULL,
                location_code TEXT NOT NULL DEFAULT ''
            )""")
            db.executemany("INSERT INTO settlements VALUES (?,?,?,?,?)", rows)
            db.execute("CREATE INDEX idx_settlements_state ON settlements(state_name)")
            db.execute("CREATE INDEX idx_settlements_state_district ON settlements(state_name,district_name)")
            db.execute("CREATE INDEX idx_settlements_place ON settlements(place_name COLLATE NOCASE)")
            db.execute("CREATE TABLE directory_metadata (key TEXT PRIMARY KEY,value TEXT NOT NULL)")
            db.executemany("INSERT INTO directory_metadata VALUES (?,?)", [
                ("source", "Census 2011 - Location Code Directory"),
                ("publisher", "Office of the Registrar General & Census Commissioner, India"),
                ("source_url", SOURCE_URL), ("source_year", "2011"),
                ("source_sha256", digest), ("settlement_records", str(len(rows))),
            ])
            db.commit()
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise SystemExit("Census birthplace database failed integrity validation.")
        os.replace(temp, output)
    finally:
        if temp.exists():
            temp.unlink()
    print(f"Built {output}: {len(rows):,} Census town/village records; SHA-256 {digest}")


def download_census_workbook():
    """Download the official Census workbook with host fallback and retries."""
    last_error = None
    for url in SOURCE_URLS:
        for attempt in range(4):
            request = urllib.request.Request(url, headers={
                "User-Agent": "JyotiSangam-build/1.0 (birthplace directory)",
                "Accept": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            })
            try:
                with urllib.request.urlopen(request, timeout=90) as response:
                    raw = response.read(MAX_BYTES + 1)
                if not raw or len(raw) > MAX_BYTES or not zipfile.is_zipfile(io.BytesIO(raw)):
                    raise ValueError("download is empty, oversized or not a valid XLSX workbook")
                print(f"Downloaded official Census 2011 workbook from {url}")
                return raw
            except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
                last_error = exc
                print(
                    f"Census download attempt {attempt + 1}/4 failed for {url}: {exc}",
                    flush=True,
                )
                if attempt < 3:
                    time.sleep(2 ** (attempt + 1))
    raise SystemExit(
        "Unable to download the official Census 2011 town/village directory "
        f"from either official host after retries: {last_error}"
    )


def main():
    build_database(download_census_workbook())


if __name__ == "__main__":
    main()
