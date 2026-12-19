# Birthplace directory

JyotiSangam provides a cascading birthplace selector:

1. State / Union Territory
2. District
3. Birthplace town or village

The selector data is built into `assets/db/india_birthplaces.db` by
`tools/build_india_birthplace_db.py` from the official Census 2011 Location
Code Directory published by the Office of the Registrar General & Census
Commissioner, India.

The app presents State → District → Birthplace. The directory contains Census
town and village settlements, not postal delivery-office records. A place
missing from this historical directory can still be typed into the manual
birthplace field.

The selected name is resolved separately through the online geocoder when an
astrology report is generated. Census administrative codes are not used as
geographic coordinates. The directory is historical (Census 2011), so current
administrative boundaries and settlement names may differ.

The Android workflow builds this database from the Census workbook and
validates its structure before packaging. The postal-office database builder
is not part of the application build.
