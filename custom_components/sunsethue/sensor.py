"""Sensor platform for SunsetHue integration."""
from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import PERCENTAGE
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity
import homeassistant.util.dt as dt_util

from .const import DOMAIN
from . import SunsetHueCoordinator

def get_magic_time(data: dict[str, Any], key: str, index: int) -> datetime | None:
    """Safely extract and parse magic hour datetime from api response."""
    times = data.get("magics", {}).get(key, [])
    if len(times) > index:
        val = times[index]
        if val:
            return dt_util.parse_datetime(val)
    return None

SENSORS_TYPES: dict[str, dict[str, Any]] = {
    "sunrise_time": {
        "name": "Sunrise Time",
        "device_class": SensorDeviceClass.TIMESTAMP,
        "event_type": "sunrise",
        "icon": "mdi:weather-sunset-up",
        "value_fn": lambda data: dt_util.parse_datetime(data.get("time")) if data.get("time") else None,
        "attr_fn": lambda data: {
            "golden_hour_start": get_magic_time(data, "golden_hour", 0),
            "golden_hour_end": get_magic_time(data, "golden_hour", 1),
            "blue_hour_start": get_magic_time(data, "blue_hour", 0),
            "blue_hour_end": get_magic_time(data, "blue_hour", 1),
            "direction": data.get("direction"),
        },
    },
    "sunrise_quality": {
        "name": "Sunrise Quality",
        "native_unit_of_measurement": PERCENTAGE,
        "event_type": "sunrise",
        "icon": "mdi:brightness-5",
        "value_fn": lambda data: round(data.get("quality", 0.0) * 100) if data.get("quality") is not None else None,
        "attr_fn": lambda data: {
            "quality_text": data.get("quality_text"),
        },
    },
    "sunrise_cloud_cover": {
        "name": "Sunrise Cloud Cover",
        "native_unit_of_measurement": PERCENTAGE,
        "event_type": "sunrise",
        "icon": "mdi:weather-partly-cloudy",
        "value_fn": lambda data: round(data.get("cloud_cover", 0.0) * 100) if data.get("cloud_cover") is not None else None,
        "attr_fn": None,
    },
    "sunset_time": {
        "name": "Sunset Time",
        "device_class": SensorDeviceClass.TIMESTAMP,
        "event_type": "sunset",
        "icon": "mdi:weather-sunset-down",
        "value_fn": lambda data: dt_util.parse_datetime(data.get("time")) if data.get("time") else None,
        "attr_fn": lambda data: {
            "golden_hour_start": get_magic_time(data, "golden_hour", 0),
            "golden_hour_end": get_magic_time(data, "golden_hour", 1),
            "blue_hour_start": get_magic_time(data, "blue_hour", 0),
            "blue_hour_end": get_magic_time(data, "blue_hour", 1),
            "direction": data.get("direction"),
        },
    },
    "sunset_quality": {
        "name": "Sunset Quality",
        "native_unit_of_measurement": PERCENTAGE,
        "event_type": "sunset",
        "icon": "mdi:brightness-4",
        "value_fn": lambda data: round(data.get("quality", 0.0) * 100) if data.get("quality") is not None else None,
        "attr_fn": lambda data: {
            "quality_text": data.get("quality_text"),
        },
    },
    "sunset_cloud_cover": {
        "name": "Sunset Cloud Cover",
        "native_unit_of_measurement": PERCENTAGE,
        "event_type": "sunset",
        "icon": "mdi:weather-partly-cloudy",
        "value_fn": lambda data: round(data.get("cloud_cover", 0.0) * 100) if data.get("cloud_cover") is not None else None,
        "attr_fn": None,
    },
}

async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the SunsetHue sensor platform."""
    coordinator: SunsetHueCoordinator = hass.data[DOMAIN][entry.entry_id]

    entities = []
    for key, info in SENSORS_TYPES.items():
        description = SensorEntityDescription(
            key=key,
            name=info["name"],
            device_class=info.get("device_class"),
            native_unit_of_measurement=info.get("native_unit_of_measurement"),
            icon=info.get("icon"),
        )
        entities.append(SunsetHueSensor(coordinator, description, info))

    async_add_entities(entities)

class SunsetHueSensor(CoordinatorEntity[SunsetHueCoordinator], SensorEntity):
    """Representation of a SunsetHue sensor."""

    entity_description: SensorEntityDescription

    def __init__(
        self,
        coordinator: SunsetHueCoordinator,
        description: SensorEntityDescription,
        info: dict[str, Any],
    ) -> None:
        """Initialize the sensor."""
        super().__init__(coordinator)
        self.entity_description = description
        self._info = info
        
        # Unique ID uses the entry ID and sensor key
        self._attr_unique_id = f"{coordinator.config_entry.entry_id}_{description.key}"
        self._attr_device_info = {
            "identifiers": {(DOMAIN, coordinator.config_entry.entry_id)},
            "name": "SunsetHue Forecast",
            "manufacturer": "SunsetHue",
            "entry_type": "service",
        }

    @property
    def native_value(self) -> Any:
        """Return the state of the sensor."""
        event_data = self.coordinator.data.get(self._info["event_type"])
        if not event_data:
            return None
        return self._info["value_fn"](event_data)

    @property
    def extra_state_attributes(self) -> dict[str, Any] | None:
        """Return extra state attributes."""
        event_data = self.coordinator.data.get(self._info["event_type"])
        if not event_data or not self._info.get("attr_fn"):
            return None
        return self._info["attr_fn"](event_data)
