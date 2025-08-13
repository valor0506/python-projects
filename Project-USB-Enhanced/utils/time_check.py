from datetime import datetime
import json
import os

settings_path = os.path.join(os.path.dirname(__file__), '..', 'config', 'settings.json')
with open(settings_path, 'r') as f:
    settings = json.load(f)

allowed_hours = settings["allowed_hours"]


start, end = allowed_hours

def is_within_allowed_hours() -> bool:
    hour = datetime.now().hour
    return start <= hour <= end
