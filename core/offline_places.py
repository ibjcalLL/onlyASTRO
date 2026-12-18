"""Bundled offline city lookup for JyotiSangam.

Coordinates and fixed standard UTC offsets are approximate reference data.
Online mode provides broader place-name lookup; time-zone conversion may still be approximate.
"""
import re

# latitude, longitude, display label, fixed UTC offset in hours
OFFLINE_LOCATIONS = {
    "kolkata": (22.5726, 88.3639, "Kolkata, West Bengal, India", 5.5),
    "newdelhi": (28.6139, 77.2090, "New Delhi, India", 5.5),
    "delhi": (28.6139, 77.2090, "New Delhi, India", 5.5),
    "mumbai": (19.0760, 72.8777, "Mumbai, Maharashtra, India", 5.5),
    "chennai": (13.0827, 80.2707, "Chennai, Tamil Nadu, India", 5.5),
    "bengaluru": (12.9716, 77.5946, "Bengaluru, Karnataka, India", 5.5),
    "bangalore": (12.9716, 77.5946, "Bengaluru, Karnataka, India", 5.5),
    "hyderabad": (17.3850, 78.4867, "Hyderabad, Telangana, India", 5.5),
    "pune": (18.5204, 73.8567, "Pune, Maharashtra, India", 5.5),
    "ahmedabad": (23.0225, 72.5714, "Ahmedabad, Gujarat, India", 5.5),
    "jaipur": (26.9124, 75.7873, "Jaipur, Rajasthan, India", 5.5),
    "lucknow": (26.8467, 80.9462, "Lucknow, Uttar Pradesh, India", 5.5),
    "patna": (25.5941, 85.1376, "Patna, Bihar, India", 5.5),
    "bhubaneswar": (20.2961, 85.8245, "Bhubaneswar, Odisha, India", 5.5),
    "guwahati": (26.1445, 91.7362, "Guwahati, Assam, India", 5.5),
    "shillong": (25.5788, 91.8933, "Shillong, Meghalaya, India", 5.5),
    "siliguri": (26.7271, 88.3953, "Siliguri, West Bengal, India", 5.5),
    "darjeeling": (27.0410, 88.2663, "Darjeeling, West Bengal, India", 5.5),
    "agartala": (23.8315, 91.2868, "Agartala, Tripura, India", 5.5),
    "ranchi": (23.3441, 85.3096, "Ranchi, Jharkhand, India", 5.5),
    "varanasi": (25.3176, 82.9739, "Varanasi, Uttar Pradesh, India", 5.5),
    "bhopal": (23.2599, 77.4126, "Bhopal, Madhya Pradesh, India", 5.5),
    "indore": (22.7196, 75.8577, "Indore, Madhya Pradesh, India", 5.5),
    "kochi": (9.9312, 76.2673, "Kochi, Kerala, India", 5.5),
    "thiruvananthapuram": (8.5241, 76.9366, "Thiruvananthapuram, Kerala, India", 5.5),
    "srinagar": (34.0837, 74.7973, "Srinagar, Jammu and Kashmir, India", 5.5),
    "chandigarh": (30.7333, 76.7794, "Chandigarh, India", 5.5),
    "amritsar": (31.6340, 74.8723, "Amritsar, Punjab, India", 5.5),
    "nagpur": (21.1458, 79.0882, "Nagpur, Maharashtra, India", 5.5),
    "surat": (21.1702, 72.8311, "Surat, Gujarat, India", 5.5),
    "visakhapatnam": (17.6868, 83.2185, "Visakhapatnam, Andhra Pradesh, India", 5.5),
    "cuttack": (20.4625, 85.8830, "Cuttack, Odisha, India", 5.5),
    "durgapur": (23.5204, 87.3119, "Durgapur, West Bengal, India", 5.5),
    "mysuru": (12.2958, 76.6394, "Mysuru, Karnataka, India", 5.5),
    "mysore": (12.2958, 76.6394, "Mysuru, Karnataka, India", 5.5),
    "mangalore": (12.9141, 74.8560, "Mangaluru, Karnataka, India", 5.5),
    "madurai": (9.9252, 78.1198, "Madurai, Tamil Nadu, India", 5.5),
    "coimbatore": (11.0168, 76.9558, "Coimbatore, Tamil Nadu, India", 5.5),
    "jodhpur": (26.2389, 73.0243, "Jodhpur, Rajasthan, India", 5.5),
    "udaipur": (24.5854, 73.7125, "Udaipur, Rajasthan, India", 5.5),
    "dhaka": (23.8103, 90.4125, "Dhaka, Bangladesh", 6.0),
    "kathmandu": (27.7172, 85.3240, "Kathmandu, Nepal", 5.75),
    "colombo": (6.9271, 79.8612, "Colombo, Sri Lanka", 5.5),
    "singapore": (1.3521, 103.8198, "Singapore", 8.0),
    "dubai": (25.2048, 55.2708, "Dubai, UAE", 4.0),
    "tokyo": (35.6762, 139.6503, "Tokyo, Japan", 9.0),
    "london": (51.5072, -0.1276, "London, United Kingdom", 0.0),
    "paris": (48.8566, 2.3522, "Paris, France", 1.0),
    "newyork": (40.7128, -74.0060, "New York, USA", -5.0),
    "toronto": (43.6532, -79.3832, "Toronto, Canada", -5.0),
    "losangeles": (34.0522, -118.2437, "Los Angeles, USA", -8.0),
    "sydney": (-33.8688, 151.2093, "Sydney, Australia", 10.0),
}

def _normalise(value):
    return re.sub(r"[^a-z0-9]+", "", str(value or "").casefold())

def offline_geocode(place):
    """Resolve a bundled city name or explicit 'latitude, longitude' pair."""
    query = str(place or "").strip()
    if not query:
        raise ValueError("Enter a city name or latitude, longitude for Offline mode.")
    coords = re.fullmatch(
        r"\s*(-?\d+(?:\.\d+)?)\s*,\s*(-?\d+(?:\.\d+)?)"
        r"(?:\s*,\s*(-?\d+(?:\.\d+)?))?\s*",
        query,
    )
    if coords:
        lat, lon = float(coords.group(1)), float(coords.group(2))
        if not (-90 <= lat <= 90 and -180 <= lon <= 180):
            raise ValueError("Coordinates must be within latitude ±90 and longitude ±180.")
        if coords.group(3) is not None:
            offset = float(coords.group(3))
            if not -12 <= offset <= 14:
                raise ValueError("UTC offset must be between -12 and +14 hours.")
        else:
            offset = max(-12.0, min(14.0, round((lon / 15.0) * 2.0) / 2.0))
        return lat, lon, f"Offline coordinates ({lat:.4f}, {lon:.4f})", offset

    key = _normalise(query)
    if key in OFFLINE_LOCATIONS:
        return OFFLINE_LOCATIONS[key]
    # Accept entries such as 'Kolkata, West Bengal, India' while preferring
    # the longest matching bundled city key.
    matches = [name for name in OFFLINE_LOCATIONS if name and name in key]
    if matches:
        return OFFLINE_LOCATIONS[max(matches, key=len)]
    raise ValueError(
        "This place is not in the offline city list. Try a supported city "
        "or enter latitude, longitude; switch to Online for broader lookup."
    )
