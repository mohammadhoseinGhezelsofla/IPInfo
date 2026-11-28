# --- Addon Constants ---
IP_API_URL = "http://ip-api.com/json/"
REQUEST_TIMEOUT = 15  # seconds
BEEP_INTERVAL_MS = 750  # Milliseconds for beeping interval
BEEP_SOUND = (500, 70)  # Frequency (Hz), Duration (ms)

# --- Field Definitions ---
# (json_key, User-facing translated label)
# This list defines the order in the settings panel and the default output order.
FIELD_DEFINITIONS = [
    ("query", _("IP Address")),
    ("country", _("Country")),
    ("countryCode", _("Country Code")),
    ("regionName", _("Region Name")),
    ("city", _("City")),
    ("zip", _("ZIP/Postal Code")),
    ("isp", _("ISP")),
    ("org", _("Organization")),
    ("as", _("AS Number/Name")),
    ("lat", _("Latitude")),
    ("lon", _("Longitude")),
    ("timezone", _("Timezone")),
    # "status" is intentionally omitted as per request
]

# Addon Name (for confspec key and settings panel title)
ADDON_NAME = "IPInfo" # Using IPInfo as it's a single word, good for keys