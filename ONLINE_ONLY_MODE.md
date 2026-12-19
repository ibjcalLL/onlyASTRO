# Online-only birthplace resolution

JyotiSangam uses online birthplace lookup through OpenStreetMap Nominatim over HTTPS. There is no Offline mode, bundled offline city gazetteer, or manual-coordinate fallback in the current application.

## Current-device location suggestion

- The user may request a current-place suggestion using Android location providers (GPS and/or mobile/network location, subject to device and permission availability).
- The app reverse-geocodes the current coordinates to a readable place label.
- A current-place suggestion is not proof of the user's birthplace. The user must confirm or edit the Place of Birth field before generating a birth chart.
- If permission, location providers, connectivity, or reverse geocoding are unavailable, the user can enter the birthplace manually and use the online forward lookup.

## Report input requirements

- Overall Prediction, Integrated reading and Astrology require name, birth date, birth time and a birthplace that can be resolved online.
- Detailed Numerology requires name and birth date; time and place are not required.
- Detailed Palmistry can be generated from guided manual observations; birth time, birthplace and palm photographs are not mandatory.
- Palm photographs are optional references. Automatic palm-photo recognition is not implemented.
- Normal in-app Text View is the compulsory primary report. PDF export is optional.
- Report history is held in memory for the current session only.

## Permissions and privacy

The Android build requests INTERNET and ACCESS_NETWORK_STATE for online lookup, and ACCESS_FINE_LOCATION / ACCESS_COARSE_LOCATION for the optional current-place suggestion. Location permission is requested when the user activates that feature. Birthplace text and location coordinates are sent to the place-lookup service only as needed for the corresponding forward or reverse geocoding request.
