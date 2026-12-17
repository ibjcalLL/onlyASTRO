# JyotiSangam — Seven-System Astrology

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
- English, Bengali, and Hindi reports
- Online place lookup by default, with saved-location fallback on network failure
- Hybrid mode (cache first, then online) and offline mode (no network requests)
- Manual latitude/longitude entry for a first-time place while offline
- Private on-device location cache and report history
- Comparative report, cross-system theme indicator, and copy-to-clipboard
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

The Android configuration currently targets API 36 and requires Android 12 (API 31) or later. The feature branch includes a debug build workflow and a separate signed-release workflow. Signed releases require a persistent keystore and GitHub Actions secrets; see the release workflow instructions in `.github/workflows/release.yml`.

## Location and privacy notes

Location lookup uses OpenStreetMap's Nominatim service. Use it responsibly, respect its usage policy, and provide appropriate attribution in distributed versions. Place names and reports are stored locally by the app; do not enter information you do not want stored on the device.

## Roadmap

- Replace compact astronomical approximations with a validated precision ephemeris
- Complete time-zone resolution for all locations, including daylight-saving transitions
- Complete KP cuspal/sub-lord calculations and Jaimini techniques
- Chinese zodiac boundary calculation using the Lunar New Year date
- More complete Vimshottari sub-period timelines
- Translation review, accessibility testing, and physical-device crash testing
- Signed release verification and Play Store hardening

