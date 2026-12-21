"""Nakshatra metadata derived from sidereal longitude."""
from core.kundali_nakshatra import nakshatra_pada

NAKSHATRA_NAMES = (
    "Ashwini", "Bharani", "Krittika", "Rohini", "Mrigashira", "Ardra",
    "Punarvasu", "Pushya", "Ashlesha", "Magha", "Purva Phalguni",
    "Uttara Phalguni", "Hasta", "Chitra", "Swati", "Vishakha",
    "Anuradha", "Jyeshtha", "Mula", "Purva Ashadha", "Uttara Ashadha",
    "Shravana", "Dhanishta", "Shatabhisha", "Purva Bhadrapada",
    "Uttara Bhadrapada", "Revati",
)
VIMSHOTTARI_LORDS = (
    "Ketu", "Venus", "Sun", "Moon", "Mars", "Rahu", "Jupiter", "Saturn", "Mercury"
)


def nakshatra_detail(sidereal_longitude):
    position = nakshatra_pada(sidereal_longitude)
    index = position["nakshatra_index"]
    return {
        **position,
        "name": NAKSHATRA_NAMES[index],
        "vimshottari_lord": VIMSHOTTARI_LORDS[index % 9],
        "quarter_name": f"Pada {position['pada']}",
        "method": "Equal 13°20′ nakshatra spans, four equal padas, Ketu-first Vimshottari sequence.",
    }
