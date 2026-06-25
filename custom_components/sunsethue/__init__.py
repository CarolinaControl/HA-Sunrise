"""The SunsetHue integration."""
from __future__ import annotations

import asyncio
from datetime import timedelta
from typing import Any
import aiohttp

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_API_KEY, Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed
import homeassistant.util.dt as dt_util

from .const import DOMAIN, API_ENDPOINT, DEFAULT_UPDATE_INTERVAL_SECONDS, LOGGER

PLATFORMS: list[Platform] = [Platform.SENSOR]

async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Set up SunsetHue from a config entry."""
    api_key = entry.data[CONF_API_KEY]

    coordinator = SunsetHueCoordinator(hass, api_key)
    
    # Fetch initial data before finishing setup so sensors have data immediately
    await coordinator.async_config_entry_first_refresh()

    hass.data.setdefault(DOMAIN, {})
    hass.data[DOMAIN][entry.entry_id] = coordinator

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)

    return True

async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    """Unload a config entry."""
    unload_ok = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unload_ok:
        hass.data[DOMAIN].pop(entry.entry_id)

    return unload_ok

class SunsetHueCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Coordinator to manage fetching data from the SunsetHue API."""

    def __init__(self, hass: HomeAssistant, api_key: str) -> None:
        """Initialize the coordinator."""
        self.api_key = api_key
        super().__init__(
            hass,
            LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=DEFAULT_UPDATE_INTERVAL_SECONDS),
        )

    async def _async_update_data(self) -> dict[str, Any]:
        """Fetch data from the SunsetHue API for both Sunrise and Sunset.

        Retrieves HA coordinates dynamically so that any system location update
        is automatically applied on the next poll.
        """
        lat = self.hass.config.latitude
        lon = self.hass.config.longitude

        if lat is None or lon is None or (lat == 0.0 and lon == 0.0):
            raise UpdateFailed("Home Assistant latitude and longitude coordinates are not set.")

        today_str = dt_util.now().strftime("%Y-%m-%d")
        session = async_get_clientsession(self.hass)
        headers = {"x-api-key": self.api_key}

        async def fetch_event_data(event_type: str) -> dict[str, Any]:
            url = f"{API_ENDPOINT}?latitude={lat}&longitude={lon}&date={today_str}&type={event_type}&model_data=true"
            try:
                LOGGER.debug("Fetching SunsetHue %s forecast for (%s, %s)", event_type, lat, lon)
                async with session.get(url, headers=headers, timeout=15) as response:
                    if response.status in (401, 403):
                        raise UpdateFailed(f"Authentication failed (HTTP {response.status}) - please check your API Key")
                    if response.status != 200:
                        raise UpdateFailed(f"SunsetHue API returned HTTP status {response.status} for {event_type}")

                    json_data = await response.json()
                    if "data" not in json_data:
                        raise UpdateFailed(f"Invalid SunsetHue response structure for {event_type}")
                    
                    return json_data["data"]
            except aiohttp.ClientError as err:
                raise UpdateFailed(f"Network error requesting {event_type} forecast: {err}") from err
            except asyncio.TimeoutError:
                raise UpdateFailed(f"Timeout requesting {event_type} forecast")

        try:
            # Fetch both sunrise and sunset forecasts concurrently
            sunrise, sunset = await asyncio.gather(
                fetch_event_data("sunrise"),
                fetch_event_data("sunset"),
            )
        except UpdateFailed:
            raise
        except Exception as err:
            raise UpdateFailed(f"Unexpected error updating SunsetHue data: {err}") from err

        return {
            "sunrise": sunrise,
            "sunset": sunset,
        }
