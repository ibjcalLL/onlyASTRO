# Online-only application mode

JyotiSangam has one permanent supported operating mode: **online-only**. There is no runtime selector or alternate offline/hybrid implementation.

- Report generation requires an active internet connection and a live HTTPS place lookup.
- Every birthplace query is resolved live; there is no saved-place cache, offline lookup, hybrid/cache-first mode, or manual-coordinate bypass.
- If the phone has no internet connection or the place service is unavailable, report generation stops with a clear error and asks the user to reconnect and retry.
- The app does not silently substitute stale or approximate cached coordinates.
- Report history is held in memory for the current app session only. It is not written to local files and is cleared when the app closes.
- Only the birthplace query is sent to the place-lookup service; name, birth date, birth time, palm observations, and generated report are not sent to that service.

This policy is enforced by automated tests. It does not solve native Android/Python startup crashes; physical-device testing remains required.
