# Birthplace input and location

JyotiSangam provides one searchable, flat **Place of Birth** dropdown on the Home dashboard. The list is built from the Census of India 2011 town/village location-code directory. It includes the settlement, district and state in each result so users can distinguish places without selecting State or District first.

The user can also type or edit the birthplace manually. Selecting a list item fills the editable Place of Birth field; it does not lock the value.

Online verification is optional and runs only when the user taps **Verify Birthplace Online**. It resolves coordinates through OpenStreetMap Nominatim. Current-device location suggestion is also optional and user-triggered; it uses Android GPS satellite only, never mobile-network/cell-tower location. A current location is only a suggestion and must not be assumed to be the birthplace.

The Census 2011 directory is a historical baseline, not a live administrative-boundary feed. Newer settlements or changed names may not appear. Manual text entry and optional online verification remain available when a place is missing. The Android build downloads a checksum-pinned CSV mirror of the official PC11_TV_DIR dataset, verifies its SHA-256 digest, extracts it, validates its columns and record count, and builds a read-only SQLite database bundled in the APK. The mirror documents this Census directory as CC0-1.0; the original publisher is the Office of the Registrar General & Census Commissioner, India. Source catalogue: https://censusindia.mha.gov.in/nada/index.php/catalog/42648. Mirror release: https://github.com/yashveeeeeeer/india-geodata/releases/download/census/2011/PC11_TV_DIR.csv.7z.


## Historical timezone resolution

Birthplace coordinates and historical timezone conversion are separate steps. The app resolves the selected place to latitude/longitude, then resolves those coordinates to an IANA timezone identifier. It converts the entered local birth date/time using the IANA rules supplied by the pinned `tzdata` package. It does not infer a timezone from longitude or use a current fixed UTC offset.

An installed `timezonefinder` dataset is preferred for offline coordinate-to-zone resolution. If it is not packaged in the Android build, the explicitly requested online birthplace verification flow can resolve the zone through Open-Meteo's `timezone=auto` response. The app still uses the IANA timezone database locally to calculate the historical offset for the actual birth date, rather than treating the service's current UTC offset as historical.

Daylight-saving clock gaps are rejected. Repeated local times during a DST rollback require the user to confirm the earlier or later occurrence. If timezone resolution fails, the chart calculation stops and asks for a verified timezone; there is no longitude-based fallback.

Open-Meteo timezone API: https://open-meteo.com/en/docs. Follow the provider's current usage and attribution terms. Commercial deployment must use an API/service plan that permits the intended use.
