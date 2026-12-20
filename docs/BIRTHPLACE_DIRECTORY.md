# Birthplace input and location

JyotiSangam provides one searchable, flat **Place of Birth** dropdown on the Home dashboard. The list is built from the Census of India 2011 town/village location-code directory. It includes the settlement, district and state in each result so users can distinguish places without selecting State or District first.

The user can also type or edit the birthplace manually. Selecting a list item fills the editable Place of Birth field; it does not lock the value.

Online verification is optional and runs only when the user taps **Verify Birthplace Online**. It resolves coordinates through OpenStreetMap Nominatim. Current-device location suggestion is also optional and user-triggered; it uses Android GPS satellite only, never mobile-network/cell-tower location. A current location is only a suggestion and must not be assumed to be the birthplace.

The Census 2011 directory is a historical baseline, not a live administrative-boundary feed. Newer settlements or changed names may not appear. Manual text entry and optional online verification remain available when a place is missing. The Android build downloads the official workbook, validates its structure and record count, and builds a read-only SQLite database bundled in the APK.
