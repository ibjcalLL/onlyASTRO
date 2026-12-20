# Birthplace dropdown and optional location

JyotiSangam provides one searchable **Place of Birth** dropdown on the Home
dashboard. The list contains Census 2011 towns and villages and is searchable
by the place name. There are no State or District selection steps. The user
may also type a birthplace manually.

The dropdown is generated from the official Office of the Registrar General
& Census Commissioner, India, Census 2011 town/village location directory.
This is a historical directory and may not include newer settlements or
administrative changes. The list is bundled into the Android app at build
time. Place names may repeat across districts; the displayed option includes
the district, state and country to distinguish them.

**Verify Birthplace Online** is optional and only runs when the user taps the
button. It uses OpenStreetMap Nominatim over HTTPS to resolve a place name to
coordinates. Astrology-dependent report generation still needs coordinates
and will perform the required online lookup if they are not already resolved.

**Suggest current location as birthplace** is also optional and only runs
after the user taps the button. It requests Android fine-location permission
and uses the GPS satellite provider only. It does not request coarse-location
permission and does not use mobile-network or cell-tower location. The
suggestion is not assumed to be the person's birthplace; the user must confirm
or edit it.

If GPS is unavailable, the user can choose a place from the dropdown or enter
it manually. If the bundled list does not contain the settlement, manual
entry and optional online lookup remain available.
