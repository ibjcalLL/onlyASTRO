# Security Policy

## Supported versions
Security fixes are applied to the latest development and release branches.

## Reporting a vulnerability
Do not publish exploit details, credentials, personal data, or an unpatched vulnerability in a public issue. Contact the repository owner privately through GitHub's repository security reporting feature. Include the affected version, impact, and reproducible steps.

## App security baseline
- Request only Android INTERNET and ACCESS_NETWORK_STATE permissions: the former enables online requests and the latter verifies the active, system-validated network. No location, contacts, camera, microphone, SMS, or storage permissions are needed.
- Keep Android application backup disabled.
- Keep report history in memory for the current session only; do not persist reports or transmit birth details to the geocoding service. Only the birthplace query is sent for place lookup.
- Scan source, dependencies, secrets, and release APKs in CI.
- Release builds must be signed with protected repository secrets. Never commit signing keys, passwords, API keys, or tokens.
- A clean automated scan is a risk-reduction measure, not a guarantee that software is malware-free.
