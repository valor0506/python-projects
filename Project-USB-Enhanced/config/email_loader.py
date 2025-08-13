# config/email_loader.py

import json
import os

def load_email_config():
    with open(os.path.join("config", "email_config.json"), "r") as f:
        return json.load(f)
