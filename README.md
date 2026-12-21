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

This is an educational astrology application, not a certified professional prediction service. Geocentric planetary positions are calculated with the open-source Astronomy Engine (VSOP87/NOVAS-derived models; documented target accuracy about one arcminute). The app's Lahiri ayanamsa and ascendant routines remain separate approximations and require independent validation; Rahu/Ketu currently use mean lunar nodes, not true nodes. KP and Jaimini techniques remain simplified. KP and Jaimini are explicitly simplified; the Dasha output currently focuses on the birth-starting Mahadasha balance and sequence. The Chinese zodiac calculation uses the Gregorian birth year and can be inaccurate for births near Chinese New Year. Verify important chart details against a trusted ephemeris and the relevant traditional method.

Astrology and numerology are cultural and spiritual practices, not scientifically validated predictions. Reports are for reflection and are not medical, legal, financial, or professional advice. Remedies are optional cultural practices; do not spend beyond your means or discontinue professional care.

## Features

- Birth name, date, local time, and birthplace input
- Selectable English, Bengali, and Hindi reports (birth-detail input remains in English)
- Standalone Android APK; no browser is required
- One searchable flat Place of Birth dropdown lists Census 2011 towns and villages, with district/state shown for disambiguation; the text field remains editable and online verification is optional
- Automatic current-location suggestions use the Android GPS satellite provider only; mobile-network / cell-tower location is not requested or used
- The user must confirm that a suggested current place is the actual birthplace and can edit it manually
- The app and non-location screens can open without an internet connection; astrology-based report generation requires successful birthplace resolution
- Six report scopes: Overall Prediction, Details Report, current-year Yearly Predictions, current-year Monthly Prediction, Advanced Forecast (next five years), and Traditional Remedies & Guidance
- Normal in-app Text View is the required primary report; PDF export is optional
- Detailed Numerology needs name/date only; Palmistry can run from manual observations without place lookup
- Optional palm-photo quality and crease-texture analysis is available; it does not automatically assign named palm lines. Major-line quality, mount gradation, hand/finger proportions and fingertip ridge-pattern categories can be recorded manually and compared through five clearly qualified school-specific lenses
- Bundled, coverage-verified Unicode fonts for all 22 Scheduled Languages, including script-specific Noto Sans UI/document faces, Noto Symbols 2, Hind Siliguri, script-specific Mukta variants, Baloo Da 2, and Tiro Devanagari Sanskrit; Bengali UI defaults to Hind Siliguri, Bengali reports use Noto Sans Bengali, and Sanskrit mantra rendering can use Tiro Devanagari Sanskrit
- Unicode text is NFC-normalized before Android-native TextView/HarfBuzz shaping; combining marks, joiners, spaces and punctuation remain attached to the surrounding script run
- Legacy ANSI/keyboard-layout fonts are not silently treated as Unicode; conversion support requires a verified source encoding map and separate user consent. Uploaded Devanagari legacy candidates are not used for Unicode Hindi/Sanskrit output
- Optional local report history stored in app-private storage (up to 20 records) when enabled; disabling it clears saved history. PDF exports are stored separately
- Comparative report, cross-system theme indicator, and copy-to-clipboard
- Six independent top-level dashboards: Home, Reports, Kundali, Remedy: Yantra and Mantra, Horoscope Matching and Settings
- Home collects shared birth details once; the same details are reused when moving between Kundali and Prediction Reports
- Kundali groups eight technical chart sections and eight life-area exploration sections
- Prediction Reports retains six choices: Overall Prediction, Details Report, current-year Yearly Predictions, current-year Monthly Prediction, Advanced Forecast (next five years), and Traditional Remedies & Guidance
- Report history and guided bilateral palm observations are secondary workflows within Reports, not extra top-level dashboards
- Horoscope Matching has separate bride/groom birth profiles and calculates Ashtakoota plus separately labelled Manglik, Rajju, Vedha, Mahendra, Stree Deergha and D1/D9 seventh-house assessments; additional regional conventions and independent reference validation remain
- Settings is an independent dashboard with persistent report-language and local-history preferences, privacy details, history clearing and app-private PDF deletion controls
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

Birthplace resolution is online-only and uses OpenStreetMap Nominatim over HTTPS. The current-device location helper uses the Android GPS satellite provider only and reverse geocoding to suggest a readable place; it does not establish where the person was born. Confirm or edit the suggested place before generating a birth chart. Only the place query is sent to Nominatim for forward geocoding; current coordinates are used for reverse geocoding when the user requests the location suggestion. If internet lookup fails, astrology-dependent reports cannot resolve the birthplace until connectivity or the service is restored. The app can still open and non-location features remain available. Detailed Numerology can be generated from name and date without a birthplace; Palmistry can be generated from manual observations without a birthplace or photographs. Astrology, Integrated and Overall reports require birth date, local birth time and birthplace. Report history can be stored locally in app-private storage when enabled (bounded to 20 records); disabling it clears saved history. PDF exports are stored separately. Time-zone conversion may be approximate for historical or daylight-saving-sensitive birth times; independently verify those cases.

## Roadmap

- Validate Astronomy Engine planetary outputs against published JPL Horizons test epochs; implement and validate Lahiri ayanamsa, true lunar nodes, and higher-precision ascendant/house methods
- Complete time-zone resolution for all locations, including daylight-saving transitions
- Complete KP cuspal/sub-lord calculations and Jaimini techniques
- Chinese zodiac boundary calculation using the Lunar New Year date
- More complete Vimshottari sub-period timelines
- Translation review, accessibility testing, and physical-device crash testing
- Signed release verification and Play Store hardening

