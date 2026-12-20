#!/usr/bin/env python3
"""Build a flat town/village birthplace index from Census 2011 data.

The original source is the Office of the Registrar General & Census
Commissioner, India. A checksum-pinned public mirror is used because the
official Census hosts refused GitHub Actions connections during the build.
The directory is a historical 2011 baseline, not a live boundary feed.
"""
import csv
import hashlib
import io
import os
import sqlite3
import subprocess
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

SOURCE_URL = (
    "https://github.com/yashveeeeeeer/india-geodata/releases/download/"
    "census/2011/PC11_TV_DIR.csv.7z"
)
SOURCE_CATALOG_URL = "https://censusindia.mha.gov.in/nada/index.php/catalog/42648"
SOURCE_ARCHIVE_SHA256 = "9a8ee60c695ae65b6bf7f313312da630d53f8ba3448ba5f490313fcf18b1b810"
OUTPUT = Path("assets/db/india_birthplaces.db")
MAX_ARCHIVE_BYTES = 10 * 1024 * 1024
# Census 2011 state/UT codes. The source directory may provide codes rather
# than administrative names; preserve useful labels without inventing names.
STATE_NAMES_2011 = {
    "01": "Jammu and Kashmir", "02": "Himachal Pradesh", "03": "Punjab",
    "04": "Chandigarh", "05": "Uttarakhand", "06": "Haryana",
    "07": "NCT of Delhi", "08": "Rajasthan", "09": "Uttar Pradesh",
    "10": "Bihar", "11": "Sikkim", "12": "Arunachal Pradesh",
    "13": "Nagaland", "14": "Manipur", "15": "Mizoram",
    "16": "Tripura", "17": "Meghalaya", "18": "Assam",
    "19": "West Bengal", "20": "Jharkhand", "21": "Odisha",
    "22": "Chhattisgarh", "23": "Madhya Pradesh", "24": "Gujarat",
    "25": "Daman and Diu", "26": "Dadra and Nagar Haveli",
    "27": "Maharashtra", "28": "Andhra Pradesh", "29": "Karnataka",
    "30": "Goa", "31": "Lakshadweep", "32": "Kerala",
    "33": "Tamil Nadu", "34": "Puducherry", "35": "Andaman and Nicobar Islands",
}
MAX_DATA_BYTES = 100 * 1024 * 1024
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
    """Parse either the source XLSX or its CSV mirror into normalized records."""
    digest = hashlib.sha256(raw).hexdigest()
    if zipfile.is_zipfile(io.BytesIO(raw)):
        rows = list(_xlsx_rows(raw))
    else:
        try:
            text = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = raw.decode("cp1252")
        rows = list(csv.reader(io.StringIO(text)))
    if len(rows) < 2:
        raise SystemExit("Census location directory is empty.")

    aliases = {
        "state": ("State Name", "State/UT Name", "State / UT Name",
                  "State/Union Territory Name", "State",
                  "State/Union Territory (UT) code", "State/UT code", "State Code"),
        "district": ("District Name", "District",
                     "District code", "District Code"),
        "place": ("Town or Village Name", "Town/Village Name", "Town or Village",
                  "Village/Town Name", "Town/Village", "Name of Town/Village",
                  "Village Name", "Town Name"),
        "code": ("Town or Village Code", "Town/Village Code",
                 "Village/Town Code", "Location Code"),
        "kind": ("Town/Village Type", "Town or Village Type", "Place Type",
                 "Area Type", "Rural/Urban"),
    }
    header_row = None
    columns = None
    for index, row in enumerate(rows[:30]):
        candidate = {key: _find_column(row, names) for key, names in aliases.items()}
        if all(candidate[key] is not None for key in ("state", "district", "place")):
            header_row, columns = index, candidate
            break
    if columns is None:
        raise SystemExit("Unrecognized Census directory columns; refusing to build an incomplete birthplace list.")

    result = set()
    for row in rows[header_row + 1:]:
        def get(key):
            idx = columns[key]
            return _text(row[idx] if idx is not None and idx < len(row) else "")
        state, district, place = get("state"), get("district"), get("place")
        if not state or not district or not place:
            continue
        # The official PC11_TV_DIR schema supplies state/district codes and
        # settlement names, rather than state/district name columns.
        if state.isdigit():
            state_code = state.zfill(2)
            state = STATE_NAMES_2011.get(state_code, "State/UT Code " + state_code)
        if district.isdigit():
            district = "District Code " + district.zfill(3)
        code = get("code")
        raw_kind = get("kind").lower()
        if raw_kind in {"town", "urban", "t"}:
            kind = "Town"
        elif raw_kind in {"village", "rural", "v"}:
            kind = "Village"
        else:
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
                ("source", "Census 2011 - Location Code Directory (PC11_TV_DIR)"),
                ("publisher", "Office of the Registrar General & Census Commissioner, India"),
                ("source_url", SOURCE_CATALOG_URL),
                ("mirror_url", SOURCE_URL),
                ("source_license", "CC0-1.0 as stated by the public mirror for this Census directory"),
                ("source_year", "2011"),
                ("source_sha256", digest),
                ("settlement_records", str(len(rows))),
            ])
            db.commit()
            if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                raise SystemExit("Census birthplace database failed integrity validation.")
        os.replace(temp, output)
    finally:
        if temp.exists():
            temp.unlink()
    print(f"Built {output}: {len(rows):,} Census town/village records; SHA-256 {digest}")


def download_census_directory():
    """Download the checksum-pinned Census CSV mirror and extract its 7z payload."""
    request = urllib.request.Request(SOURCE_URL, headers={
        "User-Agent": "JyotiSangam-build/1.0 (Census 2011 birthplace directory)",
        "Accept": "application/octet-stream",
    })
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            archive = response.read(MAX_ARCHIVE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise SystemExit(f"Unable to download the Census directory mirror: {exc}") from exc
    if not archive or len(archive) > MAX_ARCHIVE_BYTES:
        raise SystemExit("Census directory archive is empty or exceeds the permitted size.")
    digest = hashlib.sha256(archive).hexdigest()
    if digest != SOURCE_ARCHIVE_SHA256:
        raise SystemExit(f"Census directory archive checksum mismatch: {digest}")
    with tempfile.NamedTemporaryFile(suffix=".7z") as handle:
        handle.write(archive)
        handle.flush()
        with tempfile.TemporaryDirectory(prefix="jyotisangam-census-") as extract_dir:
            try:
                subprocess.run(
                    ["7z", "e", handle.name, f"-o{extract_dir}", "-y"],
                    check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                    timeout=120,
                )
            except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
                raise SystemExit(f"Unable to extract the Census 7z directory: {exc}") from exc
            csv_files = sorted(Path(extract_dir).rglob("*.csv"))
            if not csv_files:
                csv_files = sorted(Path(extract_dir).rglob("*.CSV"))
            if not csv_files:
                raise SystemExit("Census 7z archive did not contain a CSV directory file.")
            if len(csv_files) > 1:
                preferred = [path for path in csv_files if "PC11_TV_DIR" in path.name.upper()]
                if preferred:
                    csv_files = preferred
            raw = csv_files[0].read_bytes()
    if not raw or len(raw) > MAX_DATA_BYTES:
        raise SystemExit("Extracted Census directory is empty or exceeds the permitted size.")
    print(f"Downloaded and checksum-verified Census 2011 directory mirror ({len(archive):,} bytes).")
    return raw


def main():
    build_database(download_census_directory())


if __name__ == "__main__":
    main()
