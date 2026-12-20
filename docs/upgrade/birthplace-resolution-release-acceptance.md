# Birthplace Resolution — Release Acceptance Gates

## Scope

This workstream covers the Indian settlement directory, worldwide place search,
explicit candidate selection, coordinate validation, historical IANA timezone
conversion, Android permissions, privacy and failure handling.

## Implemented source-level controls

- Indian Census 2011 town/village directory is built from a checksum-pinned source
  and packaged as a read-only SQLite database.
- Worldwide Nominatim search is explicit user action, bounded, rate-limited and
  returns selectable candidates; ambiguous names are not silently resolved.
- Cached coordinates are reusable only when the displayed selected label matches
  the current birthplace field.
- Coordinates are validated as finite latitude/longitude values.
- IANA timezone history is used for local-to-UTC conversion; nonexistent local
  times are rejected and repeated daylight-saving times require user confirmation.
- GPS/current-device location is not used; Android permissions are limited to
  INTERNET and ACCESS_NETWORK_STATE.

## Offline timezone resolution gate

The current resolver prefers the optional timezonefinder polygon resolver when
installed and falls back to the online timezone provider otherwise. The current
Android dependency manifest does not yet pin or package timezonefinder.
Therefore, offline coordinate-to-IANA-zone resolution on a clean Android install
is not yet release-proven. Do not mark this gate complete until an
Android-compatible offline boundary dataset/resolver is selected, pinned,
bundled, and exercised by the APK test workflow.

## Required release verification

1. Build a clean debug/release APK and inspect the merged Android manifest.
2. Confirm no GPS, coarse/fine, background or fused-location permission is present.
3. Test Indian and worldwide birthplace search, including duplicate city names.
4. Test historical timezone conversion for pre-standard-time and DST/date-line cases.
5. Disable network and verify the offline timezone resolver on a clean install.
6. Re-enable network and test provider timeout, malformed response and HTTP errors.
7. Verify cancellation, app restart, data deletion and backup/restore behaviour.
8. Capture runtime network traffic and review provider destinations and payloads.
9. Test on physical Android 12–17 devices.
10. Archive test evidence, APK checksum, manifest report and device matrix.

## Completion rule

Source-level tests are necessary but do not establish Android device acceptance.
The workstream remains partially complete until every applicable release gate
above has recorded evidence. This document does not claim that offline timezone
resolution is already packaged in the APK.
