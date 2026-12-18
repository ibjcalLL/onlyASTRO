# Online and offline location modes

JyotiSangam opens and remains usable without an internet connection. The Home screen provides a location-mode selector with **Online** as the default and **Offline** as an optional user choice.

## Online mode (default)

- Astrology, Integrated and Overall reports resolve the birthplace through OpenStreetMap Nominatim over HTTPS.
- An internet connection is required for that lookup only; it is not required to open the app, navigate screens, view session history, copy reports, or export XML.
- The birthplace query is the only personal input sent to the place-lookup service.
- If the service is unavailable, the app shows the lookup error and the user may select Offline mode.

## Offline mode

- Uses a bundled offline gazetteer of common Indian and international cities.
- Also accepts manual coordinates as `latitude, longitude`, or `latitude, longitude, UTC offset`; for example, `22.57, 88.36, 5.5`.
- Offline lookup and chart calculation are performed locally. No birthplace query is sent over the network.
- The city list is finite. Fixed UTC offsets do not model historical daylight-saving transitions. Online mode provides broader place lookup, but time-zone conversion may also be approximate in the current Android build; verify historical or daylight-saving-sensitive birth times independently.
- Unknown city names return an actionable message instead of silently substituting a different location.

## Report input requirements

- Overall prediction, Integrated reading and Astrology require name, birth date, birth time and birthplace.
- Detailed Numerology requires name and birth date; time and place are not required.
- Detailed Palmistry can be generated from the guided observations; birth time, birthplace and palm photographs are not mandatory.
- Palm photographs are optional report references. The app does not claim automatic palm-photo recognition.
- Session report history is kept in memory and cleared when the app closes.

## Permissions

The Android build retains INTERNET and ACCESS_NETWORK_STATE so the user can use the default Online lookup. Offline mode does not need a network connection.
