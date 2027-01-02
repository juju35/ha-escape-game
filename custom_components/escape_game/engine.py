"""A game: its puzzles, the entities that solve them, and how far the players are."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from homeassistant.const import CONF_ENTITY_ID, CONF_NAME, STATE_UNAVAILABLE, STATE_UNKNOWN
from homeassistant.core import Event, EventStateChangedData, HomeAssistant, callback
from homeassistant.helpers.event import async_track_state_change_event
from homeassistant.helpers.storage import Store

from .const import CONF_TARGET, DOMAIN, STORAGE_VERSION


class EscapeGame:
    """Follows the entities of the puzzles, and remembers what is solved across restarts."""

    def __init__(self, hass: HomeAssistant, entry_id: str, puzzles: list[dict[str, str]]) -> None:
        self._hass = hass
        self._puzzles = {puzzle[CONF_NAME]: puzzle for puzzle in puzzles}
        self._store: Store[dict[str, Any]] = Store(hass, STORAGE_VERSION, f"{DOMAIN}.{entry_id}")
        self._solved: set[str] = set()
        # The last state that each entity really had.
        self._last: dict[str, str] = {}
        self._listeners: set[Callable[[], None]] = set()

    async def async_load(self) -> None:
        """A puzzle taken out of the options is forgotten."""
        self._solved = set((await self._store.async_load() or {}).get("solved", [])) & self._puzzles.keys()

    async def async_remove(self) -> None:
        await self._store.async_remove()

    async def async_save(self) -> None:
        await self._store.async_save(self._data())

    @callback
    def async_start(self) -> Callable[[], None]:
        """A puzzle is solved when its entity changes to the right state, not because it is already in it."""
        entities = {puzzle[CONF_ENTITY_ID] for puzzle in self._puzzles.values()}
        for entity_id in entities:
            if state := self._hass.states.get(entity_id):
                self._moved(entity_id, state.state)
        return async_track_state_change_event(self._hass, entities, self._changed)

    @callback
    def _changed(self, event: Event[EventStateChangedData]) -> None:
        state = event.data["new_state"]
        if state is None or not self._moved(state.entity_id, state.state):
            return
        for name, puzzle in self._puzzles.items():
            if puzzle[CONF_ENTITY_ID] == state.entity_id and state.state.casefold() == puzzle[CONF_TARGET].casefold():
                self.async_solve(name)

    @callback
    def _moved(self, entity_id: str, state: str) -> bool:
        """Whether an entity left a state for another: a new attribute, or a sensor that comes back, is not a move."""
        if state in (STATE_UNAVAILABLE, STATE_UNKNOWN):
            return False
        before = self._last.get(entity_id)
        self._last[entity_id] = state
        return before is not None and before.casefold() != state.casefold()

    @callback
    def async_solve(self, name: str) -> bool:
        """Solve a puzzle; False when the game has none of this name."""
        known = next((puzzle for puzzle in self._puzzles if puzzle.casefold() == name.strip().casefold()), None)
        if known is None:
            return False
        if known not in self._solved:
            self._update(self._solved | {known})
        return True

    @callback
    def async_reset(self) -> None:
        self._update(set())

    @callback
    def _update(self, solved: set[str]) -> None:
        self._solved = solved
        self._store.async_delay_save(self._data, 1)
        for listener in list(self._listeners):
            listener()

    def _data(self) -> dict[str, Any]:
        return {"solved": sorted(self._solved)}

    @callback
    def async_listen(self, listener: Callable[[], None]) -> Callable[[], None]:
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    @property
    def summary(self) -> dict[str, Any]:
        total, done = len(self._puzzles), len(self._solved)
        status = "escaped" if total and done == total else "in_progress" if done else "ready"
        return {"solved_count": done, "total_puzzles": total, "game_status": status}
