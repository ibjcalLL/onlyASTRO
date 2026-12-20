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
- Place of Birth has a single searchable dropdown listing Census towns and villages; there are no State or District selection steps. Manual text entry is also available
- Online birthplace verification is optional and runs only when the user taps its button
- Current-location suggestions are optional and run only when the user taps the suggestion button; they use the Android GPS satellite provider only, never mobile-network / cell-tower location
- The user must confirm that a suggested current place is the actual birthplace and can edit it manually
- The app and non-location screens can open without an internet connection; astrology-based report generation requires successful birthplace resolution
- Six report scopes: Overall Prediction, Details Report, current-year Yearly Predictions, current-year Monthly Prediction, Advanced Forecast (next five years), and Traditional Remedies & Guidance
- Normal in-app Text View is the required primary report; PDF export is optional
- Detailed Numerology needs name/date only; Palmistry can run from manual observations without place lookup
- Palm photographs are optional references; automatic palm-photo recognition is not implemented
- Noto font assets and script-aware rendering support are bundled for the 22 Scheduled Languages (languages sharing a writing system share its font; actual translation coverage is currently English, Bengali and Hindi)
- Session-only report history; reports are not persisted to local storage
- Comparative report, cross-system theme indicator, and copy-to-clipboard
- Five independent dashboards: Home, Kundali, Prediction Reports, Horoscope Matching and Settings
- Home collects shared birth details once; the same details are reused when moving between Kundali and Prediction Reports
- Kundali groups eight technical chart sections and eight life-area exploration sections
- Prediction Reports retains six choices: Overall Prediction, Details Report, current-year Yearly Predictions, current-year Monthly Prediction, Advanced Forecast (next five years), and Traditional Remedies & Guidance
- Report history and guided bilateral palm observations are secondary workflows within Reports, not extra top-level dashboards
- Horoscope Matching has a separate dashboard overview; bride/groom input and compatibility calculations are not yet implemented
- Settings is an independent information dashboard; persistent preference controls are not yet implemented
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

Birthplace selection defaults to the bundled Census 2011 town/village dropdown, with manual entry also available. Online coordinate verification uses OpenStreetMap Nominatim over HTTPS only when the user requests it or when a report requiring astrology coordinates is generated. Current-device location is an optional, user-triggered suggestion using the Android GPS satellite provider only; it does not establish where the person was born. Mobile-network / cell-tower location is not requested or used. Confirm or edit the suggested place before generating a birth chart. If internet lookup fails, astrology-dependent reports cannot resolve the birthplace until connectivity or the service is restored. The app can still open and non-location features remain available. Detailed Numerology can be generated from name and date without a birthplace; Palmistry can be generated from manual observations without a birthplace or photographs. Astrology, Integrated and Overall reports require birth date, local birth time and birthplace. Report history remains in memory for the current session only. Time-zone conversion may be approximate for historical or daylight-saving-sensitive birth times; independently verify those cases.

## Roadmap

- Replace compact astronomical approximations with a validated precision ephemeris
- Complete time-zone resolution for all locations, including daylight-saving transitions
- Complete KP cuspal/sub-lord calculations and Jaimini techniques
- Chinese zodiac boundary calculation using the Lunar New Year date
- More complete Vimshottari sub-period timelines
- Translation review, accessibility testing, and physical-device crash testing
- Signed release verification and Play Store hardening

