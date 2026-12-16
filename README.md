# JyotiSangam — Multi-System Astrology

JyotiSangam is a Python/Kivy Android app prototype combining seven methods: Vedic sidereal, Western tropical, KP-inspired, Jaimini-inspired, Vimshottari Dasha, Pythagorean numerology, and Chinese zodiac.

Each report begins with **Strong Points**, **Weak Points**, and **Problems to watch**, then presents the six-system comparison, a Sangam Concordance Index, and Yantra/Mantra suggestions. Mantras use four lines: Sanskrit in Devanagari, Bengali-script rendering, Roman transliteration, and Hindi meaning.

## Accuracy and scope
This is an educational prototype. Planetary positions use compact analytical approximations, and KP/Jaimini modules are simplified. It is not a certified ephemeris or professional prediction service. Validate chart output against a trusted ephemeris before relying on it. Astrology is a cultural/spiritual practice, not a scientific prediction or substitute for professional advice.

## Features
- English birth inputs: name, date, local time, place
- English, Bengali, or Hindi report language
- Online place lookup by default, with automatic fallback to previously saved locations when the network is unavailable\n- Optional Hybrid mode (use saved locations first, then online lookup) and Offline mode (no network requests)\n- Private on-device location cache; manual latitude,longitude entry for first-time places while offline\n- Place-name geocoding via OpenStreetMap Nominatim
- Six-system comparison, strengths, weaknesses, problem themes, and remedies
- On-device report history and text sharing
- Innovation: cross-system theme agreement, shown as the Sangam Concordance Index (not a probability)

## Run
Desktop: `python -m pip install -r requirements.txt && python main.py`
Android: `pip install buildozer cython==0.29.34 && buildozer android debug`

GitHub Actions builds a debug APK artifact. Test on physical devices running Android 12–17 before release. API target is 36; minimum API is 31.

## Roadmap
Precision licensed ephemeris, complete Panchang and dasha, transit calendar, compatibility, divisional charts, PDF export, complete offline time-zone database, translation review, signed release and Play Store hardening.
