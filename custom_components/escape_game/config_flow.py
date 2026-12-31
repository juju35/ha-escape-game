"""Config flow for Escape Game."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_SCENARIO, DOMAIN


class EscapeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle config flow for Escape Game."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            name = str(user_input[CONF_SCENARIO]).strip() or "Living Room Mystery"
            await self.async_set_unique_id(f"{DOMAIN}_{name.lower()}")
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=name, data={CONF_SCENARIO: name})

        schema = vol.Schema({vol.Required(CONF_SCENARIO, default="Living Room Mystery"): str})
        return self.async_show_form(step_id="user", data_schema=schema)
