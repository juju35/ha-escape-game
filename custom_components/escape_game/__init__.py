"""Escape Game integration."""

from __future__ import annotations

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigEntryState
from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, ServiceCall
from homeassistant.exceptions import ServiceValidationError
from homeassistant.helpers import config_validation as cv
from homeassistant.helpers.typing import ConfigType

from .const import ATTR_CONFIG_ENTRY_ID, CONF_PUZZLES, DOMAIN, SERVICE_RESET_GAME, SERVICE_SOLVE_PUZZLE
from .engine import EscapeGame

PLATFORMS: list[Platform] = [Platform.SENSOR]
CONFIG_SCHEMA = cv.config_entry_only_config_schema(DOMAIN)

type EscapeConfigEntry = ConfigEntry[EscapeGame]


def _entry_of(hass: HomeAssistant, call: ServiceCall) -> EscapeConfigEntry:
    """The game of a call: the only one, or the one that is given."""
    entries = [e for e in hass.config_entries.async_entries(DOMAIN) if e.state is ConfigEntryState.LOADED]
    if wanted := call.data.get(ATTR_CONFIG_ENTRY_ID):
        entries = [e for e in entries if e.entry_id == wanted]
    if len(entries) != 1:
        raise ServiceValidationError(translation_domain=DOMAIN, translation_key="which_one")
    return entries[0]


async def async_setup(hass: HomeAssistant, config: ConfigType) -> bool:
    async def solve(call: ServiceCall) -> None:
        if not _entry_of(hass, call).runtime_data.async_solve(call.data["puzzle"]):
            raise ServiceValidationError(
                translation_domain=DOMAIN,
                translation_key="unknown_puzzle",
                translation_placeholders={"puzzle": call.data["puzzle"]},
            )

    async def reset(call: ServiceCall) -> None:
        _entry_of(hass, call).runtime_data.async_reset()

    game = {vol.Optional(ATTR_CONFIG_ENTRY_ID): cv.string}
    solve_schema = vol.Schema({**game, vol.Required("puzzle"): cv.string})
    hass.services.async_register(DOMAIN, SERVICE_SOLVE_PUZZLE, solve, schema=solve_schema)
    hass.services.async_register(DOMAIN, SERVICE_RESET_GAME, reset, schema=vol.Schema(game))
    return True


async def async_setup_entry(hass: HomeAssistant, entry: EscapeConfigEntry) -> bool:
    game = entry.runtime_data = EscapeGame(hass, entry.entry_id, entry.options.get(CONF_PUZZLES, []))
    await game.async_load()
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    entry.async_on_unload(game.async_start())
    entry.async_on_unload(entry.add_update_listener(_options_changed))
    return True


async def _options_changed(hass: HomeAssistant, entry: EscapeConfigEntry) -> None:
    await hass.config_entries.async_reload(entry.entry_id)


async def async_unload_entry(hass: HomeAssistant, entry: EscapeConfigEntry) -> bool:
    unloaded = await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
    if unloaded:
        await entry.runtime_data.async_save()
    return unloaded


async def async_remove_entry(hass: HomeAssistant, entry: EscapeConfigEntry) -> None:
    await EscapeGame(hass, entry.entry_id, []).async_remove()
