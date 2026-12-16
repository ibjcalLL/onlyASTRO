# Security Policy

## Supported versions
Security fixes are applied to the latest development and release branches.

## Reporting a vulnerability
Do not publish exploit details, credentials, personal data, or an unpatched vulnerability in a public issue. Contact the repository owner privately through GitHub's repository security reporting feature. Include the affected version, impact, and reproducible steps.

## App security baseline
- Request only the Android INTERNET permission for online place lookup.
- Keep Android application backup disabled.
- Store reports in the app's private application storage; do not transmit birth details to the geocoding service.
- Scan source, dependencies, secrets, and release APKs in CI.
- Release builds must be signed with protected repository secrets. Never commit signing keys, passwords, API keys, or tokens.
- A clean automated scan is a risk-reduction measure, not a guarantee that software is malware-free.
