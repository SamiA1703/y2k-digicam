"""
Y2K Digicam - Settings Manager
Last used filter, intensity etc save kore
"""

import json
import os


SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "last_filter": "1",
    "last_intensity": 1.0,
    "total_sessions": 0,
}


def load_settings():
    """Settings file theke load kore"""
    if not os.path.exists(SETTINGS_FILE):
        return DEFAULT_SETTINGS.copy()
    
    try:
        with open(SETTINGS_FILE, 'r') as f:
            settings = json.load(f)
        # Make sure all keys exist
        for key, val in DEFAULT_SETTINGS.items():
            if key not in settings:
                settings[key] = val
        return settings
    except:
        return DEFAULT_SETTINGS.copy()


def save_settings(settings):
    """Settings file e save kore"""
    try:
        with open(SETTINGS_FILE, 'w') as f:
            json.dump(settings, f, indent=2)
    except Exception as e:
        print(f"⚠️  Settings save error: {e}")