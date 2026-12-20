# Birthplace, timezone and privacy — completion gates

## Implemented baseline

- Birthplace selection uses a bundled India Census town/village directory and explicit worldwide lookup through a fixed HTTPS Nominatim endpoint. The user must select the exact online candidate; the app does not silently use the first match.
- Nominatim responses are bounded and validated; requests are serialized to at most one per second and identify the app with a User-Agent.
- Timezone resolution uses IANA identifiers, prefers the offline timezone polygon database when installed, and otherwise uses the explicit online Open-Meteo timezone lookup. The Android package pins the `tzdata` dependency.
- Local-to-UTC conversion uses IANA historical transitions and rejects nonexistent wall times. Ambiguous wall times require the user to confirm the earlier or later occurrence.
- The app requests Internet and network-state permissions only; it does not request GPS location permissions.
- Birth details, verified birthplace coordinates and report history are held in app memory during the session. The report-language preference is persisted in app configuration.
- PDF exports are created only on user request and stored in the app-private `reports` directory. Settings now offers confirmed deletion of app-generated PDFs in that directory; it cannot delete copies saved or shared elsewhere.
- Optional palm photos are copied into app-private `palm_photos` storage. Turning off photo attachment deletes the app-copied originals and previews. Provider originals remain under the user's control.
- Network destinations identified in the source are Nominatim (place search), Open-Meteo (timezone lookup fallback), and Google's connectivity-check endpoint (internet reachability probe). Each provider has its own policy and retention practices outside the app's control.

## Regression coverage added

- Historical pre-standard-time Kolkata offset (existing test).
- New York daylight-saving gap and fold (existing tests).
- Kathmandu 1986 forward transition with a 15-minute offset change.
- Lord Howe Island 30-minute daylight-saving fold.
- Apia's skipped calendar date following a date-line change.
- App-private PDF listing/deletion, preservation of unrelated files, and symlink-path rejection.
- Optional palm-photo deletion, preservation of unrelated files, and symlink-path rejection.
- Manifest permission and privacy-disclosure contract checks.

## Remaining external/device verification

- Confirm the bundled Android timezone database version and historical transition behaviour on supported Android 12–17 devices, including a device with no network.
- Perform a complete runtime network capture on physical devices to verify that no additional destinations or payloads are emitted by optional libraries or platform services.
- Review provider policy wording and current Nominatim usage-policy compliance before public release.
- Verify app-data backup/restore and uninstall behaviour on physical Android devices. `android.allow_backup = False` is configured, but OEM-specific lifecycle behaviour still needs device validation.
- Test cancellation, timeout, malformed responses and provider errors end-to-end on Android.
- Confirm deletion UX and actual filesystem cleanup on Android, including app restart and permission-denied cases.

## Completion status

**Code-level privacy and lifecycle controls: implemented with regression tests. Historical timezone edge-case coverage: expanded.**

Do not label the whole workstream 100% complete until the remaining external/device verification above passes. In particular, repository source inspection cannot prove the absence of runtime traffic from every Android platform component or third-party library.
