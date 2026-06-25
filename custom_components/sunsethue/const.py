"""Constants for the SunsetHue integration."""
import logging

DOMAIN = "sunsethue"

# Configuration keys
CONF_API_KEY = "api_key"

# Defaults
DEFAULT_UPDATE_INTERVAL_SECONDS = 7200  # 2 hours updates are fresh enough and cost-effective (12 requests/day per event)

# API
API_ENDPOINT = "https://api.sunsethue.com/event"

LOGGER = logging.getLogger(__package__)
