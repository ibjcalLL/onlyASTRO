#!/usr/bin/env python3
"""Build the bundled India postal-office SQLite index from a pinned CSV.

The upstream mirror is an unofficial republication of the Department of Posts
All India Pincode Directory. Its latest verified snapshot in this repository
is dated 2024-06-30; it is not represented as a current official feed.
"""
import csv
import hashlib
import io
import os
import sqlite3
import time
import urllib.error
import urllib.request
from pathlib import Path

SOURCE_COMMIT = "d817d3e652e8167a70507350d9a8e4acda9113ef"
SOURCE_URL = (
    "https://raw.githubusercontent.com/dropdevrahul/pincodes-india/"
    f"{SOURCE_COMMIT}/pincode.csv"
)
OUTPUT = Path("assets/db/india_pincodes.db")
MIN_ROWS = 150_000
MIN_PIN_CODES = 19_000
MAX_CSV_BYTES = 40 * 1024 * 1024
DOWNLOAD_ATTEMPTS = 5
RETRYABLE_HTTP_STATUS = {408, 425, 429, 500, 502, 503, 504}


def download_csv(url=SOURCE_URL, attempts=DOWNLOAD_ATTEMPTS):
    """Download with bounded retries; fail fast on permanent HTTP errors."""
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": "JyotiSangam-build/1.1",
            "Accept": "text/csv",
            "Cache-Control": "no-cache",
        },
    )
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read(MAX_CSV_BYTES + 1)
            if len(raw) > MAX_CSV_BYTES:
                raise SystemExit("PIN directory CSV exceeds the 40 MiB safety limit.")
            if not raw:
                raise OSError("PIN directory source returned an empty response.")
            return raw
        except urllib.error.HTTPError as exc:
            if exc.code not in RETRYABLE_HTTP_STATUS or attempt + 1 >= attempts:
                raise
            delay = min(2 ** attempt, 30)
            print(f"PIN CSV server returned HTTP {exc.code}; retrying in {delay}s.")
            time.sleep(delay)
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            if attempt + 1 >= attempts:
                raise
            delay = min(2 ** attempt, 30)
            print(f"PIN CSV download failed ({exc}); retrying in {delay}s.")
            time.sleep(delay)
    raise RuntimeError("PIN directory download exhausted all retry attempts.")


def build_database(raw, output=OUTPUT):
    digest = hashlib.sha256(raw).hexdigest()
    text = raw.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    required = {
        "Pincode", "OfficeName", "OfficeType", "Delivery",
        "District", "StateName",
    }
    if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
        raise SystemExit(f"Unexpected PIN CSV schema: {reader.fieldnames!r}")

    rows = []
    seen_pins = set()
    for row in reader:
        pin = (row.get("Pincode") or "").strip()
        office = (row.get("OfficeName") or "").strip()
        state = (row.get("StateName") or "").strip()
        if (
            len(pin) != 6 or not pin.isdigit() or pin.startswith("0")
            or not office or not state
        ):
            continue

        def coord(key):
            value = (row.get(key) or "").strip()
            try:
                number = float(value)
                return number if -180 <= number <= 180 else None
            except (TypeError, ValueError):
                return None

        seen_pins.add(pin)
        rows.append((
            pin, office, row.get("OfficeType", ""), row.get("Delivery", ""),
            row.get("District", ""), state, row.get("RegionName", ""),
            row.get("DivisionName", ""), row.get("CircleName", ""),
            row.get("Taluk", ""), coord("Latitude"), coord("Longitude"),
        ))

    if len(rows) < MIN_ROWS or len(seen_pins) < MIN_PIN_CODES:
        raise SystemExit(
            f"Directory incomplete: {len(rows)} office records, "
            f"{len(seen_pins)} unique PINs; refusing to replace existing database."
        )

    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    temp_output = output.with_name(output.name + ".tmp")
    if temp_output.exists():
        temp_output.unlink()

    try:
        db = sqlite3.connect(temp_output)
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
            db.executemany(
                "INSERT INTO post_offices VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                rows,
            )
            db.execute("CREATE INDEX idx_post_offices_pincode ON post_offices(pincode)")
            db.execute(
                "CREATE INDEX idx_post_offices_state_district "
                "ON post_offices(state_name, district)"
            )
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
                "source_snapshot_date": "2024-06-30",
                "source_csv_sha256": digest,
                "office_records": str(len(rows)),
                "unique_pincodes": str(len(seen_pins)),
                "warning": (
                    "Historical community mirror snapshot; verify against "
                    "current Department of Posts data"
                ),
            }
            db.executemany(
                "INSERT INTO directory_metadata VALUES (?,?)", metadata.items()
            )
            db.commit()
            db.execute("PRAGMA optimize")
        finally:
            db.close()

        # Validate the completed temporary DB before replacing the last good copy.
        check = sqlite3.connect(temp_output)
        try:
            integrity = check.execute("PRAGMA integrity_check").fetchone()[0]
            stored_rows = check.execute("SELECT COUNT(*) FROM post_offices").fetchone()[0]
            if integrity != "ok" or stored_rows != len(rows):
                raise SystemExit("Built PIN database failed integrity/record-count validation.")
        finally:
            check.close()
        os.replace(temp_output, output)
    finally:
        if temp_output.exists():
            temp_output.unlink()

    print(
        f"Built {output}: {len(rows):,} postal offices, "
        f"{len(seen_pins):,} unique PIN codes; CSV SHA-256 {digest}"
    )


def main():
    build_database(download_csv())


if __name__ == "__main__":
    main()
