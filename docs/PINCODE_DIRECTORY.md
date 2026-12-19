# Bundled India PIN-code directory

JyotiSangam builds an SQLite postal-office lookup database at
`assets/db/india_pincodes.db` using `tools/build_india_pincode_db.py`.
The Android build runs this generator before tests and APK packaging.

## Data provenance and freshness

The currently pinned source is the public CSV mirror
`dropdevrahul/pincodes-india`, commit
`677e1afdac9fef75cb000f442d56d827b337d3ff` (snapshot dated 2024-05-05).
It contains the all-India postal-office directory, including post-office name,
PIN, office type, delivery status, district, state, circle, region, division,
taluk and source coordinates. The build verifies minimum record and PIN counts
and records the CSV SHA-256 in the database metadata.

**This is a historical snapshot, not a claim of current 2026 completeness.**
The Department of Posts' official Open Government Data resource is updated
monthly: https://www.data.gov.in/resource/all-india-pincode-directory-till-last-month
Before replacing the pinned source, obtain the latest official CSV export,
verify its schema and record counts, update the source URL/commit and snapshot
date, and run the builder/tests. Do not silently substitute an unverified
third-party file.

## Runtime behavior

- PIN search reads every matching post-office row from the bundled SQLite DB.
- Multiple offices sharing a PIN are shown separately for user selection.
- If the bundled database is absent or has no match, the app tries its online
  postal lookup fallback.
- Postal data is only used to suggest a readable locality. Its coordinates are
  never used for astrology calculations.
- The selected locality still passes through JyotiSangam's online birthplace
  geocoder. There is no offline coordinate or time-zone fallback.

## Attribution

Source data is attributed to the Department of Posts / Government of India
Open Government Data ecosystem. Preserve the source provenance and applicable
Government Open Data Licence terms when redistributing refreshed data.
