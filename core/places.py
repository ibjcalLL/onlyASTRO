"""Nominatim place lookup; network is used only for geocoding."""
import json
from urllib.parse import urlencode
from urllib.request import Request,urlopen
from datetime import datetime,timedelta,timezone
def geocode(place):
    url="https://nominatim.openstreetmap.org/search?"+urlencode({"q":place,"format":"jsonv2","limit":1})
    req=Request(url,headers={"User-Agent":"JyotiSangam/0.1 birth-chart location lookup"})
    with urlopen(req,timeout=18) as r: data=json.loads(r.read().decode())
    if not data: raise ValueError("Place not found. Include city, region and country.")
    return float(data[0]["lat"]),float(data[0]["lon"]),data[0].get("display_name",place)
def local_to_utc(date_text,time_text,lat,lon,place):
    from zoneinfo import ZoneInfo
    local=datetime.strptime(date_text+" "+time_text,"%Y-%m-%d %H:%M")
    try:
        from timezonefinder import TimezoneFinder
        zone=TimezoneFinder().timezone_at(lat=lat,lng=lon)
        if zone: return local.replace(tzinfo=ZoneInfo(zone)).astimezone(timezone.utc)
    except Exception: pass
    if any(x in place.lower() for x in ("india","kolkata","mumbai","delhi","chennai","bengaluru","hyderabad")):
        return (local-timedelta(hours=5,minutes=30)).replace(tzinfo=timezone.utc)
    return (local-timedelta(hours=max(-12,min(14,round(lon/15))))).replace(tzinfo=timezone.utc)
