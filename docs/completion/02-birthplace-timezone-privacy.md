# Birthplace, timezone and privacy — completion gates

## Current baseline
Birthplace lookup uses a fixed HTTPS Nominatim endpoint, bounded responses and rate limiting. The timezone path uses IANA zone identifiers and detects ambiguous/nonexistent local times. GPS/device location is not used. The app has an in-app privacy disclosure.

## Required acceptance gates
- [ ] Verify all coordinate sources reject booleans, NaN, infinity and out-of-range latitude/longitude.
- [ ] Test historical IANA timezone transitions, DST gaps/folds, half-hour and quarter-hour offsets, date-line changes and pre-standard-time dates.
- [ ] Verify historical timezone database availability and documented fallback behaviour on Android.
- [ ] Confirm no hidden network requests, telemetry, GPS permission, location listener or silent geocoding occurs.
- [ ] Inventory every network destination, payload, retention responsibility and user-triggered action.
- [ ] Verify provider policy links and current Nominatim usage-policy compliance, including rate limiting and identifying User-Agent.
- [ ] Test offline, timeout, malformed response, provider error and user cancellation paths.
- [ ] Review privacy copy against actual runtime behaviour and Android manifest permissions.

## Completion rule
Mark 100% only after code, manifest, network inspection, historical timezone tests and Android permission review all pass.