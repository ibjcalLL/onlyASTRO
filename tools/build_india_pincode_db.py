#!/usr/bin/env python3
"""Build the bundled India postal-office SQLite index from a pinned source CSV.

Source snapshot: dropdevrahul/pincodes-india, commit
677e1afdac9fef75cb000f442d56d827b337d3ff (CSV snapshot dated 2024-05-05).
The dataset is a historical complete directory snapshot, not a live official
feed. Refresh the source pin only after validating a newer Department of Posts
Open Government Data export.
"""
import csv
import hashlib
import io
import os
import sqlite3
import urllib.request
from pathlib import Path

SOURCE_URL = (
    "https://raw.githubusercontent.com/dropdevrahul/pincodes-india/"
    "677e1afdac9fef75cb000f442d56d827b337d3ff/pincode.csv"
)
SOURCE_COMMIT = "677e1afdac9fef75cb000f442d56d827b337d3ff"
OUTPUT = Path("assets/db/india_pincodes.db")
MIN_ROWS = 150_000
MIN_PIN_CODES = 19_000
MAX_CSV_BYTES = 40 * 1024 * 1024


def main():
    request = urllib.request.Request(
        SOURCE_URL,
        headers={"User-Agent": "JyotiSangam-build/1.0", "Accept": "text/csv"},
    )
    with urllib.request.urlopen(request, timeout=45) as response:
        raw = response.read(MAX_CSV_BYTES + 1)
    if len(raw) > MAX_CSV_BYTES:
        raise SystemExit("PIN directory CSV exceeds the 40 MiB safety limit.")
    digest = hashlib.sha256(raw).hexdigest()
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    required = {"Pincode", "OfficeName", "OfficeType", "Delivery", "District", "StateName"}
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        raise SystemExit(f"Unexpected PIN CSV schema: {reader.fieldnames!r}")

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    if OUTPUT.exists():
        OUTPUT.unlink()
    db = sqlite3.connect(OUTPUT)
    try:
        db.execute("PRAGMA journal_mode=OFF")
        db.execute("PRAGMA synchronous=OFF")
        db.execute("""
            CREATE TABLE post_offices (
                pincode TEXT NOT NULL,
                office_name TEXT NOT NULL,
                office_type TEXT,
                delivery_status TEXT,
                district TEXT,
                state_name TEXT NOT NULL,
                region_name TEXT,
                division_name TEXT,
                circle_name TEXT,
                taluk TEXT,
                latitude REAL,
                longitude REAL
            )
        """)
        rows = []
        seen_pins = set()
        for row in reader:
            pin = (row.get("Pincode") or "").strip()
            office = (row.get("OfficeName") or "").strip()
            state = (row.get("StateName") or "").strip()
            if len(pin) != 6 or not pin.isdigit() or pin.startswith("0") or not office or not state:
                continue
            seen_pins.add(pin)
            def coord(key):
                value = (row.get(key) or "").strip()
                try:
                    number = float(value)
                    return number if -180 <= number <= 180 else None
                except (TypeError, ValueError):
                    return None
            rows.append((
                pin, office, row.get("OfficeType", ""), row.get("Delivery", ""),
                row.get("District", ""), state, row.get("RegionName", ""),
                row.get("DivisionName", ""), row.get("CircleName", ""),
                row.get("Taluk", ""), coord("Latitude"), coord("Longitude"),
            ))
        if len(rows) < MIN_ROWS or len(seen_pins) < MIN_PIN_CODES:
            raise SystemExit(
                f"Directory incomplete: {len(rows)} office records, "
                f"{len(seen_pins)} unique PINs."
            )
        db.executemany(
            "INSERT INTO post_offices VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", rows
        )
        db.execute("CREATE INDEX idx_post_offices_pincode ON post_offices(pincode)")
        db.execute("CREATE INDEX idx_post_offices_state_district ON post_offices(state_name, district)")
        db.execute("""
            CREATE TABLE directory_metadata (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        metadata = {
            "source": "All India Pincode Directory; public CSV mirror",
            "source_repository": "https://github.com/dropdevrahul/pincodes-india",
            "source_commit": SOURCE_COMMIT,
            "source_snapshot_date": "2024-05-05",
            "source_csv_sha256": digest,
            "office_records": str(len(rows)),
            "unique_pincodes": str(len(seen_pins)),
            "warning": "Historical snapshot; verify against current Department of Posts data",
        }
        db.executemany("INSERT INTO directory_metadata VALUES (?,?)", metadata.items())
        db.commit()
        db.execute("PRAGMA optimize")
    finally:
        db.close()
    print(
        f"Built {OUTPUT}: {len(rows):,} postal offices, "
        f"{len(seen_pins):,} unique PIN codes; CSV SHA-256 {digest}"
    )


if __name__ == "__main__":
    main()
