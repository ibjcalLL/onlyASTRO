# Online-only location mode

During Android startup and location-flow stabilization, JyotiSangam deliberately
supports **online-only** place resolution.

- A live HTTPS lookup is required for every birth-place query.
- Saved-place cache, hybrid mode, offline mode, and manual-coordinate bypass
  are disabled in this phase.
- If the phone has no internet connection or the place service is unavailable,
  the app displays a clear error and asks the user to reconnect and retry.
- The app does not silently substitute stale or approximate cached coordinates.

This reduces location-mode branches; it does not solve native Android/Python
startup crashes. Device testing remains required.
