# Birthplace lookup

JyotiSangam uses a birthplace-only workflow. It does not request, read, track, or reverse-geocode the device's current location.

## Selecting the actual birthplace

- Use one shared birthplace selector in Home and both Horoscope Matching profiles.
- Type at least three characters before local suggestions appear; Indian Census town/village matches filter as the user types.
- Use the worldwide search action in the same selector for other locations, then explicitly select the exact city, town or village result. The public Nominatim service is not queried on every keystroke.
- Optionally enter both latitude and longitude in the selector to override the selected place's representative coordinates. Both values are required together and must be within latitude -90..90 and longitude -180..180.
- Place names are selected rather than freely typed into calculation-ready birthplace fields. Changing a selected name invalidates its cached coordinates.
- The selected place coordinates are used for chart calculation only while the displayed birthplace text remains unchanged.
- If a place name is ambiguous, the user must choose the exact result. The app does not silently accept the first result.
- No GPS, network-location, cell-tower, fused-location, or device-location provider is used. The app has no Android location permission.

## Report input requirements

- Overall Prediction, Integrated reading and Astrology require name, birth date, birth time and a named birthplace that can be resolved.
- Detailed Numerology requires name and birth date; time and place are not required.
- Detailed Palmistry can be generated from guided manual observations; birth time, birthplace and palm photographs are not mandatory.
- Palm photographs are optional references. Automatic palm-photo recognition is not implemented.
- Normal in-app Text View is the compulsory primary report. PDF export is optional.
- Report history is held in memory for the current session only.

## Permissions and privacy

The Android build requests INTERNET for explicit online birthplace and timezone lookups, and ACCESS_NETWORK_STATE for network status. It does not request ACCESS_FINE_LOCATION, ACCESS_COARSE_LOCATION, background location, or any other device-location permission. Device coordinates are never collected or sent to a place-lookup service.
