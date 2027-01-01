"""Diagnostics: how far the game is, without the names of the puzzles nor their solutions."""

from __future__ import annotations

from typing import Any

from homeassistant.core import HomeAssistant

from . import EscapeConfigEntry
from .const import VERSION


async def async_get_config_entry_diagnostics(hass: HomeAssistant, entry: EscapeConfigEntry) -> dict[str, Any]:
    return {"version": VERSION, **entry.runtime_data.summary}
