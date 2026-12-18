# JyotiSangam — Integrated Astrology, Numerology & Palmistry

JyotiSangam is an educational Python/Kivy Android application that presents a comparative view of seven traditions and approaches:

1. Vedic sidereal astrology
2. Western tropical astrology
3. KP-inspired star/sub-lord interpretation
4. Jaimini-inspired Chara Karaka ranking
5. Vimshottari birth Mahadasha
6. Pythagorean numerology
7. Chinese zodiac

Reports begin with **Strong Points**, **Weak Points**, and **Problems to watch**, followed by the seven-system comparison, the Sangam Concordance Index, and optional traditional Yantra/Mantra suggestions. Mantras are shown in Devanagari, Bengali script, Roman transliteration, and Hindi meaning.

## Accuracy and scope

This is an educational prototype, not a certified ephemeris or professional prediction service. Planetary positions and some derived techniques use compact analytical approximations. KP and Jaimini are explicitly simplified; the Dasha output currently focuses on the birth-starting Mahadasha balance and sequence. The Chinese zodiac calculation uses the Gregorian birth year and can be inaccurate for births near Chinese New Year. Verify important chart details against a trusted ephemeris and the relevant traditional method.

Astrology and numerology are cultural and spiritual practices, not scientifically validated predictions. Reports are for reflection and are not medical, legal, financial, or professional advice. Remedies are optional cultural practices; do not spend beyond your means or discontinue professional care.

## Features

- Birth name, date, local time, and birthplace input
- Selectable English, Bengali, and Hindi reports (birth-detail input remains in English)
- Standalone Android APK; no browser is required
- Mandatory validated internet connection to open and use the app; dashboards remain locked while offline
- Continuous connectivity checks, reconnect/retry gate, and report cancellation when internet is lost
- Online-only place lookup and report generation; no offline or hybrid runtime
- No offline or hybrid location mode, saved-place cache, or manual-coordinate bypass
- Session-only report history; reports are not persisted to local storage
- Comparative report, cross-system theme indicator, and copy-to-clipboard
- Premium five-tab navigation: Home, Integrated Insights, Reports, History and Settings
- Unified Insights hub combines astrology, numerology and bilateral palmistry without duplicate top-level dashboards
- Combined Sangam analysis, detailed traditional method views, and integrated forecast/remedy report
- OpenStreetMap Nominatim place lookup

## Run on desktop

```bash
python -m pip install -r requirements.txt
python main.py
```

## Build Android APK

The Android workflow renders the SVG logo to PNG before building. For a local build, install the system dependencies required by Buildozer, then:

```bash
python -m pip install --upgrade pip setuptools wheel
python -m pip install "cython==0.29.34" buildozer
rsvg-convert -w 512 -h 512 -o assets/jyotisangam_logo.png assets/jyotisangam_logo.svg
buildozer android debug
```

The Android build uses CPython 3.11.18 for both the target interpreter and hostpython, with Kivy 2.3.1 and the repository-pinned python-for-android checkout. The startup patch enables UTF-8 mode through CPython 3.11's `PyPreConfig` before initializing an isolated `PyConfig`; the exact call order and runtime pin are regression-tested and checked by both Android CI workflows. See [Android Python startup contract](docs/ANDROID_PYTHON_STARTUP.md) for the rationale and validation details. Python 3.11.18 is a source-only security release; python-for-android builds it from source. The Android configuration currently targets API 36 and requires Android 12 (API 31) or later. The repository includes a pull-request debug build workflow and a separate signed-release workflow. Signed releases require a persistent keystore and GitHub Actions secrets; see the release workflow instructions in `.github/workflows/release.yml`.

## Language support

The report-language selector supports English, বাংলা (Bengali), and हिन्दी (Hindi). Birth-detail fields intentionally accept English text and standard numeric date/time formats for consistent data entry. Report headings, summaries, seven-system names, planetary names, and remedy guidance are localized. Mantras are presented in Devanagari, Bengali script, Roman transliteration, and Hindi meaning.

## Location and privacy notes

The entire application requires a validated active internet connection. On Android, JyotiSangam checks the active network for both INTERNET and VALIDATED capabilities, checks again when the app resumes, and rechecks every three seconds while running. If connectivity is lost, a non-dismissible connection gate blocks use until the user reconnects. Report generation checks connectivity before work, after place lookup, and before displaying results. If the phone is offline or the place service is unavailable, the app asks the user to reconnect and retry. There is no offline or hybrid lookup, saved-place cache, or manual-coordinate bypass. Report history is kept in memory for the current app session only and is cleared when the app closes. Only the birthplace query is sent to the place-lookup service; other birth details are processed by the app.

## Roadmap

- Replace compact astronomical approximations with a validated precision ephemeris
- Complete time-zone resolution for all locations, including daylight-saving transitions
- Complete KP cuspal/sub-lord calculations and Jaimini techniques
- Chinese zodiac boundary calculation using the Lunar New Year date
- More complete Vimshottari sub-period timelines
- Translation review, accessibility testing, and physical-device crash testing
- Signed release verification and Play Store hardening

