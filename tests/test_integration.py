"""A game from its options to the escape, each game on its own, and across restarts."""

import json

import pytest
from homeassistant.config_entries import SOURCE_USER
from homeassistant.data_entry_flow import FlowResultType
from homeassistant.exceptions import ServiceValidationError
from pytest_homeassistant_custom_component.common import MockConfigEntry

from custom_components.escape_game.const import CONF_PUZZLES, CONF_SCENARIO, DOMAIN
from custom_components.escape_game.diagnostics import async_get_config_entry_diagnostics

PUZZLES = [
    {"name": "Drawer", "entity_id": "binary_sensor.drawer", "target_state": "on"},
    {"name": "Code", "entity_id": "input_text.code", "target_state": "4242"},
]


async def _setup(hass, name="Attic", puzzles=PUZZLES) -> MockConfigEntry:
    options = {CONF_PUZZLES: puzzles}
    entry = MockConfigEntry(domain=DOMAIN, title=name, unique_id=name, data={CONF_SCENARIO: name}, options=options)
    entry.add_to_hass(hass)
    assert await hass.config_entries.async_setup(entry.entry_id)
    await hass.async_block_till_done()
    return entry


def _status(hass, game="attic") -> tuple[str, str]:
    solved = hass.states.get(f"sensor.{game}_solved_puzzles").state
    return solved, hass.states.get(f"sensor.{game}_game_status").state


async def _set(hass, entity_id, state) -> None:
    hass.states.async_set(entity_id, state)
    await hass.async_block_till_done()


async def test_the_entities_solve_the_puzzles(hass) -> None:
    await _set(hass, "binary_sensor.drawer", "on")
    await _setup(hass)
    assert _status(hass) == ("0", "ready")
    await _set(hass, "binary_sensor.drawer", "off")
    await _set(hass, "binary_sensor.drawer", "on")
    await _set(hass, "input_text.code", "0000")
    assert _status(hass) == ("1", "in_progress")
    await _set(hass, "input_text.code", "4242")
    # Closing the drawer again does not undo it.
    await _set(hass, "binary_sensor.drawer", "off")
    assert _status(hass) == ("2", "escaped")
    await hass.services.async_call(DOMAIN, "reset_game", {}, blocking=True)
    assert _status(hass) == ("0", "ready")


async def test_actions_act_on_one_game(hass) -> None:
    await _setup(hass)
    cave = await _setup(hass, "Cave")
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "solve_puzzle", {"puzzle": "Drawer"}, blocking=True)
    target = {"config_entry_id": cave.entry_id}
    await hass.services.async_call(DOMAIN, "solve_puzzle", {"puzzle": "drawer", **target}, blocking=True)
    with pytest.raises(ServiceValidationError):
        await hass.services.async_call(DOMAIN, "solve_puzzle", {"puzzle": "Window", **target}, blocking=True)
    assert _status(hass) == ("0", "ready")
    assert _status(hass, "cave") == ("1", "in_progress")


async def test_a_game_survives_a_restart_and_goes_with_its_entry(hass, hass_storage) -> None:
    entry = await _setup(hass)
    await hass.services.async_call(DOMAIN, "solve_puzzle", {"puzzle": "Drawer"}, blocking=True)
    assert await hass.config_entries.async_reload(entry.entry_id)
    await hass.async_block_till_done()
    assert _status(hass) == ("1", "in_progress")
    await hass.config_entries.async_remove(entry.entry_id)
    assert f"{DOMAIN}.{entry.entry_id}" not in hass_storage


async def test_options_add_and_remove_puzzles(hass) -> None:
    entry = await _setup(hass, puzzles=[])
    flow = hass.config_entries.options
    result = await flow.async_init(entry.entry_id)
    assert result["step_id"] == "add"
    await flow.async_configure(result["flow_id"], PUZZLES[0])
    await hass.async_block_till_done()
    assert entry.options[CONF_PUZZLES] == PUZZLES[:1]
    assert hass.states.get("sensor.attic_puzzles").state == "1"

    result = await flow.async_init(entry.entry_id)
    assert result["type"] is FlowResultType.MENU
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "add"})
    result = await flow.async_configure(result["flow_id"], PUZZLES[0])
    assert result["errors"] == {"name": "duplicate"}

    result = await flow.async_init(entry.entry_id)
    result = await flow.async_configure(result["flow_id"], {"next_step_id": "remove"})
    await flow.async_configure(result["flow_id"], {CONF_PUZZLES: ["Drawer"]})
    await hass.async_block_till_done()
    assert entry.options[CONF_PUZZLES] == []


async def test_flow(hass) -> None:
    for expected in (FlowResultType.CREATE_ENTRY, FlowResultType.ABORT):
        result = await hass.config_entries.flow.async_init(DOMAIN, context={"source": SOURCE_USER})
        result = await hass.config_entries.flow.async_configure(result["flow_id"], {CONF_SCENARIO: "Attic"})
        assert result["type"] is expected


async def test_diagnostics_do_not_give_the_solutions(hass) -> None:
    found = await async_get_config_entry_diagnostics(hass, await _setup(hass))
    assert found["total_puzzles"] == 2
    assert "4242" not in json.dumps(found)


async def test_what_is_already_open_solves_nothing(hass) -> None:
    """Neither its battery, nor its return after a restart."""
    hass.states.async_set("binary_sensor.drawer", "on", {"battery": 90})
    await _setup(hass)
    hass.states.async_set("binary_sensor.drawer", "on", {"battery": 89})
    await hass.async_block_till_done()
    await _set(hass, "binary_sensor.drawer", "unavailable")
    await _set(hass, "binary_sensor.drawer", "on")
    assert _status(hass) == ("0", "ready")
    # Closed while it was not seen, then opened.
    await _set(hass, "binary_sensor.drawer", "off")
    await _set(hass, "binary_sensor.drawer", "unavailable")
    await _set(hass, "binary_sensor.drawer", "on")
    assert _status(hass) == ("1", "in_progress")


async def test_case_only_change_does_not_solve_an_already_matching_puzzle(hass) -> None:
    await _set(hass, "input_text.code", "Blue")
    await _setup(hass, puzzles=[PUZZLES[1] | {"target_state": "blue"}])
    await _set(hass, "input_text.code", "BLUE")
    assert _status(hass) == ("0", "ready")
    await _set(hass, "input_text.code", "red")
    await _set(hass, "input_text.code", "BLUE")
    assert _status(hass) == ("1", "escaped")
