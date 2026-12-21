# Repository security scanning

JyotiSangam uses layered automated checks. This workflow adds Trivy filesystem
scanning to the existing Python dependency audit, Bandit, CodeQL and Gitleaks
checks.

## Enforced Trivy policy

- Scan repository files for vulnerabilities, secrets and common configuration
  and infrastructure-as-code misconfigurations.
- Fail the workflow on detected HIGH or CRITICAL findings that have a fix.
- Ignore unfixed vulnerability records for the blocking gate; they still need
  periodic review and must not be treated as harmless.
- Run on pull requests, pushes to main, weekly and on manual dispatch.
- Grant the job read-only repository permissions and do not persist checkout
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

Static scanners cannot prove an APK is malware-free and cannot replace runtime
testing, signing-key protection, Android platform protections, or review of
third-party dependencies. Treat every finding as requiring triage; do not
silence a finding without documenting why it is a false positive or accepted
risk.
