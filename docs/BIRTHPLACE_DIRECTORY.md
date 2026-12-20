# Birthplace directory and selection

JyotiSangam uses two complementary birthplace sources:

1. A bundled, searchable Census 2011 town-and-village directory for Indian settlements.
2. An explicit worldwide place search that presents up to eight candidate results. The user selects the exact town, village or city.

The app does not use GPS, current-device location, cell-tower location, fused location providers, or reverse geocoding. No Android location permission is requested. Device location is not relevant to historical birth data and is never substituted for the birthplace.

The worldwide search is triggered only by the user's Search action, requires at least three characters, and is throttled to respect the public geocoder's usage policy. Ambiguous names require an explicit candidate selection. Coordinates are retained for the selected result and reused only while the birthplace field remains unchanged. Editing the place invalidates the cached coordinates.

Manual text entry remains available. Before astrology calculation, the place must resolve to one unambiguous named location. The selected coordinates are then used for historical timezone resolution. The timezone is resolved using the IANA timezone database where available or the online timezone service. Historical daylight-saving gaps and repeated local times are handled explicitly; the app does not estimate timezone from longitude.

The Census 2011 directory is a historical baseline, not a live administrative-boundary feed. Newer settlements or changed names may not appear. The Android build downloads a checksum-pinned CSV mirror of the official PC11_TV_DIR dataset, verifies its SHA-256 digest, extracts it, validates its columns and record count, and builds a read-only SQLite database bundled in the APK. The original publisher is the Office of the Registrar General & Census Commissioner, India. Source catalogue: https://censusindia.mha.gov.in/nada/index.php/catalog/42648.

## Timezone resolution

An installed timezonefinder dataset is preferred for offline coordinate-to-timezone resolution. If it is unavailable, the online timezone service is used. If timezone resolution fails, astrology calculation stops and asks the user to resolve the timezone; there is no longitude-based fallback.
