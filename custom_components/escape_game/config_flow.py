"""Config flow of Escape Game."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigEntry, ConfigFlow, ConfigFlowResult, OptionsFlow
from homeassistant.const import CONF_ENTITY_ID, CONF_NAME
from homeassistant.core import callback
from homeassistant.helpers.selector import EntitySelector, SelectSelector, SelectSelectorConfig

from .const import CONF_PUZZLES, CONF_SCENARIO, CONF_TARGET, DOMAIN

PUZZLE = vol.Schema(
    {
        vol.Required(CONF_NAME): str,
        vol.Required(CONF_ENTITY_ID): EntitySelector(),
        vol.Required(CONF_TARGET, default="on"): str,
    }
)


class EscapeConfigFlow(ConfigFlow, domain=DOMAIN):
    """Asks for a name."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            name = user_input[CONF_SCENARIO].strip() or "Escape Game"
            await self.async_set_unique_id(name.casefold())
            self._abort_if_unique_id_configured()
            return self.async_create_entry(title=name, data={CONF_SCENARIO: name})
        schema = vol.Schema({vol.Required(CONF_SCENARIO, default="Escape Game"): str})
        return self.async_show_form(step_id="user", data_schema=schema)

    @staticmethod
    @callback
    def async_get_options_flow(config_entry: ConfigEntry) -> OptionsFlow:
        return EscapeOptionsFlow()


class EscapeOptionsFlow(OptionsFlow):
    """Adds the puzzles of the game, and takes them out."""

    @property
    def _puzzles(self) -> list[dict[str, str]]:
        return list(self.config_entry.options.get(CONF_PUZZLES, []))

    async def async_step_init(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if not self._puzzles:
            return await self.async_step_add()
        return self.async_show_menu(step_id="init", menu_options=["add", "remove"])

    async def async_step_add(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            puzzle = {
                CONF_NAME: user_input[CONF_NAME].strip(),
                CONF_ENTITY_ID: user_input[CONF_ENTITY_ID],
                CONF_TARGET: user_input[CONF_TARGET].strip(),
            }
            if puzzle[CONF_NAME].casefold() in (known[CONF_NAME].casefold() for known in self._puzzles):
                errors[CONF_NAME] = "duplicate"
            else:
                return self.async_create_entry(data={CONF_PUZZLES: [*self._puzzles, puzzle]})
        schema = self.add_suggested_values_to_schema(PUZZLE, user_input)
        return self.async_show_form(step_id="add", data_schema=schema, errors=errors)

    async def async_step_remove(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        if user_input is not None:
            kept = [p for p in self._puzzles if p[CONF_NAME] not in user_input[CONF_PUZZLES]]
            return self.async_create_entry(data={CONF_PUZZLES: kept})
        names = [puzzle[CONF_NAME] for puzzle in self._puzzles]
        selector = SelectSelector(SelectSelectorConfig(options=names, multiple=True))
        schema = vol.Schema({vol.Required(CONF_PUZZLES, default=[]): selector})
        return self.async_show_form(step_id="remove", data_schema=schema)
