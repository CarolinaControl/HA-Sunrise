"""Config flow for SunsetHue integration."""
from __future__ import annotations

from typing import Any
import aiohttp
import voluptuous as vol

from homeassistant import config_entries
from homeassistant.const import CONF_API_KEY
from homeassistant.helpers.aiohttp_client import async_get_clientsession
import homeassistant.util.dt as dt_util

from .const import DOMAIN, API_ENDPOINT, LOGGER

async def validate_api(hass, api_key: str, lat: float, lon: float) -> None:
    """Validate the API key by making a request to the SunsetHue API.

    Uses model_data=false to verify credentials using only 1 credit.
    """
    session = async_get_clientsession(hass)
    today_str = dt_util.now().strftime("%Y-%m-%d")
    
    url = f"{API_ENDPOINT}?latitude={lat}&longitude={lon}&date={today_str}&type=sunset&model_data=false"
    headers = {"x-api-key": api_key}
    
    try:
        async with session.get(url, headers=headers, timeout=10) as response:
            if response.status in (401, 403):
                raise InvalidAuth
            if response.status != 200:
                raise CannotConnect
    except aiohttp.ClientError as err:
        raise CannotConnect from err

class SunsetHueConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Handle a config flow for SunsetHue."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> config_entries.ConfigFlowResult:
        """Handle the initial step."""
        errors: dict[str, str] = {}

        # 1. Retrieve the Home Assistant location coordinates
        lat = self.hass.config.latitude
        lon = self.hass.config.longitude

        # Ensure coordinates are set and not default 0.0/0.0 which indicates unconfigured
        if lat is None or lon is None or (lat == 0.0 and lon == 0.0):
            return self.async_show_form(
                step_id="user",
                errors={"base": "missing_coordinates"},
                data_schema=vol.Schema({}),
            )

        if user_input is not None:
            # 2. Limit the integration to a single instance for simplicity and efficiency
            await self.async_set_unique_id(DOMAIN)
            self._abort_if_unique_id_configured()

            api_key = user_input[CONF_API_KEY]
            try:
                await validate_api(self.hass, api_key, lat, lon)
            except InvalidAuth:
                errors["base"] = "invalid_auth"
            except CannotConnect:
                errors["base"] = "cannot_connect"
            except Exception:  # pylint: disable=broad-except
                LOGGER.exception("Unexpected exception during API validation")
                errors["base"] = "unknown"
            else:
                return self.async_create_entry(
                    title="SunsetHue",
                    data=user_input,
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({
                vol.Required(CONF_API_KEY): str,
            }),
            errors=errors,
        )

class CannotConnect(Exception):
    """Error to indicate we cannot connect."""

class InvalidAuth(Exception):
    """Error to indicate there is invalid auth."""
