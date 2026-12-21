# Repository security scanning

JyotiSangam uses layered automated checks. The repository malware workflow
extends the ClamAV scan already performed on generated Android APKs to source
files and checked-in assets. Existing Python dependency auditing, Bandit,
CodeQL and Gitleaks checks remain enabled.

## Enforced malware-scan policy

- Install ClamAV from the Ubuntu runner package repositories.
- Refresh malware signatures before scanning.
- Recursively scan repository files and checked-in assets.
- Fail the workflow when ClamAV reports an infected file or scan error.
- Run on pull requests, pushes to main, weekly and on manual dispatch.
- Grant read-only repository permissions and do not persist checkout
  credentials.

## Required repository-owner settings

These settings cannot be safely enabled by a source-code pull request and must
be reviewed in GitHub repository settings:

1. Enable the Dependency graph and Dependabot security updates.
2. Enable secret scanning and push protection where available.
3. Enable private vulnerability reporting.
4. Protect main: require pull requests, required successful security/build
   checks, at least one independent review, stale approval dismissal, and
   conversation resolution. Block force pushes and branch deletion.
5. Require signed commits if the contributor workflow supports it.
6. Restrict Actions to approved actions and pin third-party actions to full
   commit SHAs; allow only the minimum GITHUB_TOKEN permissions.
7. Store Android signing credentials only as protected Actions secrets or
   environment secrets. Never place keystores, passwords, API keys or tokens
   in the repository or build logs.

## Runtime caveat

A clean ClamAV scan is not proof that software is malware-free. Antivirus
signatures can miss new or obfuscated threats. Continue to review dependencies,
test APKs on supported Android versions, protect signing keys, and triage all
scanner findings rather than suppressing them without documented justification.
