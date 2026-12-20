# Birthplace input and location

JyotiSangam uses one active **Place of Birth** text field on the Home dashboard.
Enter the town, village or city where the person was born. The **Verify
Birthplace Online** action checks the name through the online place resolver
and displays the resolved coordinates. The original text remains editable.

There are no State, District or Census locality dropdowns. Birthplace
coordinates are resolved online through OpenStreetMap Nominatim when verified
or when an astrology-dependent report is generated. Internet access is
required for coordinate resolution.

The separate **Suggest current location as birthplace** action requests Android
fine-location permission and uses the GPS satellite provider only. It does not
request coarse-location permission and does not use the mobile-network or
cell-tower location provider. The result is only a suggestion: the user must
confirm that the current place is actually the person's birthplace.

If GPS is unavailable, the user can still enter the birthplace manually. If
online place lookup is unavailable, the app keeps the entered text and reports
the lookup error; astrology-dependent calculations need a successful online
coordinate resolution.
