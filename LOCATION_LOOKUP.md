# Birthplace lookup

JyotiSangam uses a birthplace-only workflow. It does not request, read, track, or reverse-geocode the device's current location.

## Selecting the actual birthplace

- Search the bundled Census 2011 Indian town/village directory.
- Search worldwide places explicitly and select the exact city, town or village result from the candidate list.
- The selected place coordinates are used for chart calculation only while the displayed birthplace text remains unchanged.
- If a place name is ambiguous, the user must choose the exact result. The app does not silently accept the first result.
- Manual place text is supported, but it must resolve to one unambiguous place before astrology calculations can proceed.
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
