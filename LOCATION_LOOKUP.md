# Birthplace lookup

JyotiSangam resolves named birthplaces through OpenStreetMap Nominatim over HTTPS. An internet connection is required for this lookup.

## Current-device location suggestion

- The user may request a current-place suggestion using Android GPS and/or mobile-network location, subject to device and permission availability.
- The app reverse-geocodes the current coordinates to a readable place label.
- A current-place suggestion is not proof of the user's birthplace. Confirm or edit the Place of Birth field before generating a birth chart.
- If permission, location providers, connectivity, or reverse geocoding are unavailable, enter the birthplace as a named place and retry when the place service is reachable.

## Report input requirements

- Overall Prediction, Integrated reading and Astrology require name, birth date, birth time and a named birthplace that can be resolved.
- Detailed Numerology requires name and birth date; time and place are not required.
- Detailed Palmistry can be generated from guided manual observations; birth time, birthplace and palm photographs are not mandatory.
- Palm photographs are optional references. Automatic palm-photo recognition is not implemented.
- Normal in-app Text View is the compulsory primary report. PDF export is optional.
- Report history is held in memory for the current session only.

## Permissions and privacy

The Android build requests INTERNET and ACCESS_NETWORK_STATE for place lookup, and ACCESS_FINE_LOCATION / ACCESS_COARSE_LOCATION for the optional current-place suggestion. Location permission is requested when the user activates that feature. Place names and current coordinates are sent to the place-lookup service only as needed for forward or reverse geocoding.
