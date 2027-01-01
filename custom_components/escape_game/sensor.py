"""Sensors of Escape Game."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorDeviceClass, SensorEntity, SensorStateClass
from homeassistant.core import HomeAssistant
from homeassistant.helpers.device_registry import DeviceEntryType, DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import EscapeConfigEntry
from .const import DOMAIN, STATUSES

PARALLEL_UPDATES = 0


async def async_setup_entry(
    hass: HomeAssistant, entry: EscapeConfigEntry, async_add_entities: AddEntitiesCallback
) -> None:
    async_add_entities(EscapeSensor(entry, key) for key in ("solved_count", "total_puzzles", "game_status"))


class EscapeSensor(SensorEntity):
    """How far the players are."""

    _attr_has_entity_name = True
    _attr_should_poll = False

    def __init__(self, entry: EscapeConfigEntry, key: str) -> None:
        self._game = entry.runtime_data
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry.entry_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, entry.entry_id)},
            name=entry.title,
            entry_type=DeviceEntryType.SERVICE,
        )
        if key == "game_status":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = STATUSES
        else:
            self._attr_state_class = SensorStateClass.MEASUREMENT

    async def async_added_to_hass(self) -> None:
        self.async_on_remove(self._game.async_listen(self.async_write_ha_state))

    @property
    def native_value(self) -> Any:
        return self._game.summary[self._key]
