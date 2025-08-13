import json
import os
from geopy.geocoders import Nominatim
from geopy.distance import geodesic

# Load config/settings.json
settings_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'settings.json')
with open(settings_path, 'r') as f:
    settings = json.load(f)

allowed_location = tuple(settings["allowed_location"])
location_radius_km = settings["location_radius_km"]

def is_location_safe() -> bool:
    geolocator = Nominatim(user_agent="usb_security")
    loc = geolocator.geocode('175 5th Avenue NYC')  # NOTE: Hardcoded for testing
    if not loc:
        return False
    current = (loc.latitude, loc.longitude)
    distance = geodesic(current, allowed_location).km
    return distance <= location_radius_km
