"""Sensor platform for Escape Game."""

from __future__ import annotations

from typing import Any

from homeassistant.components.sensor import SensorEntity, SensorStateClass
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .engine import EscapeEngine


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    engine: EscapeEngine = hass.data[DOMAIN][entry.entry_id]["engine"]
    entities = [
        EscapeSensor(engine, entry.entry_id, "solved_count", SensorStateClass.MEASUREMENT),
        EscapeSensor(engine, entry.entry_id, "game_status", None),
    ]
    hass.data[DOMAIN][entry.entry_id]["entities"] = entities
    async_add_entities(entities)


class EscapeSensor(SensorEntity):
    """Escape Game status sensor."""

    _attr_has_entity_name = True

    def __init__(
        self,
        engine: EscapeEngine,
        entry_id: str,
        key: str,
        state_class: SensorStateClass | None,
    ) -> None:
        self._engine = engine
        self._key = key
        self._attr_translation_key = key
        self._attr_unique_id = f"{entry_id}_{key}"
        if state_class is not None:
            self._attr_state_class = state_class

    @property
    def native_value(self) -> Any:
        return self._engine.summary()[self._key]
