"""Escape Game integration."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall

from .const import CONF_SCENARIO, DOMAIN, SERVICE_RESET_GAME, SERVICE_SOLVE_PUZZLE
from .engine import EscapeEngine

PLATFORMS: list[Platform] = [Platform.SENSOR]


async def async_setup_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    engine = EscapeEngine(str(entry.data.get(CONF_SCENARIO, "Escape Game")))
    hass.data.setdefault(DOMAIN, {})[entry.entry_id] = {"engine": engine, "entities": []}

    async def handle_solve(call: ServiceCall) -> None:
        for data in list(hass.data.get(DOMAIN, {}).values()):
            data["engine"].mark_solved(call.data["puzzle_id"])
            for ent in data["entities"]:
                ent.async_write_ha_state()

    async def handle_reset(_call: ServiceCall) -> None:
        for data in list(hass.data.get(DOMAIN, {}).values()):
            data["engine"].reset()
            for ent in data["entities"]:
                ent.async_write_ha_state()

    if not hass.services.has_service(DOMAIN, SERVICE_SOLVE_PUZZLE):
        hass.services.async_register(
            DOMAIN,
            SERVICE_SOLVE_PUZZLE,
            handle_solve,
            schema=vol.Schema({vol.Required("puzzle_id"): str}),
        )
    if not hass.services.has_service(DOMAIN, SERVICE_RESET_GAME):
        hass.services.async_register(DOMAIN, SERVICE_RESET_GAME, handle_reset)

    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: ConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        hass.data.get(DOMAIN, {}).pop(entry.entry_id, None)
        if not hass.data.get(DOMAIN):
            hass.services.async_remove(DOMAIN, SERVICE_SOLVE_PUZZLE)
            hass.services.async_remove(DOMAIN, SERVICE_RESET_GAME)
    return unloaded
