# Bundled India PIN-code directory

JyotiSangam builds an SQLite postal-office lookup database at `assets/db/india_pincodes.db` using `tools/build_india_pincode_db.py`. The Android build runs this generator before tests and APK packaging.

## Directory fields and lookup

The database retains one row per post office, not one row per PIN. It stores PIN, post-office name, office type, delivery status, district, state, circle, region, division, taluk and source coordinates. The current Home interface does not ask users to enter or select a PIN code. It uses cascading State / Union Territory → District → Birthplace Locality selectors; locality names are drawn from the post-office directory.

Postal data only suggests a readable birthplace. A post-office name may not be the exact settlement or birth facility. Postal office coordinates are not used in horoscope calculations. The selected named place still goes through JyotiSangam's online geocoder.

## Refresh using the official Department of Posts CSV

Preferred source: https://www.data.gov.in/resource/all-india-pincode-directory-till-last-month (Department of Posts, Government of India; advertised monthly updates).

Download the CSV from the official resource page, preserve the original file, record its actual publication/retrieval date, then use the builder to validate and generate the SQLite database. Do not claim the bundled snapshot is current unless the actual official source date and CSV checksum are recorded.

## Current fallback snapshot

Without a refreshed official CSV, the Android build still uses the pinned public mirror `dropdevrahul/pincodes-india`, commit `677e1afdac9fef75cb000f442d56d827b337d3ff` (2024-05-05). This is a historical fallback, **not a verified current 2026 directory**. Do not silently describe it as current.

## Attribution

Attribute refreshed data to the Department of Posts, Government of India, All India Pincode Directory, Open Government Data Platform India, under the Government Open Data Licence - India: https://www.data.gov.in/Godl
