# Birthplace directory

JyotiSangam's Home screen uses three cascading selectors:

1. State / Union Territory
2. District
3. Birthplace — actual Census towns and villages

The selector data is built into `assets/db/india_birthplaces.db` by `tools/build_india_birthplace_db.py` from the official **Census 2011 - Location Code Directory** published by the Office of the Registrar General & Census Commissioner, India.

Official source: https://censusindia.gov.in/nada/index.php/catalog/42648

The directory includes State/UT, District, Sub-District, Town and Village geography. JyotiSangam currently presents State → District → Birthplace, with the selected town/village identified in the option label. Post-office names, PIN codes, delivery offices and postal-office coordinates are not used in these dropdowns.

## Important data-age note

This is the official Census 2011 directory, not a live 2026 administrative register. Administrative boundaries and settlement names may have changed since 2011. A town/village absent from the historical directory can still be entered in the existing manual birthplace field. The chosen place is resolved separately through the online geocoder; Census location codes are not used as horoscope coordinates.

The Android workflow downloads the official workbook at build time, validates the workbook structure and minimum record count, and creates the SQLite database. If the source layout changes or the download is incomplete, the build fails rather than silently restoring post-office names.

## Attribution

Office of the Registrar General & Census Commissioner, India, Population Census 2011, Census 2011 - Location Code Directory (PC11_TV_DIR).
