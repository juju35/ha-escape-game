"""Constants of the Escape Game integration."""

from typing import Final

DOMAIN: Final = "escape_game"
VERSION: Final = "1.0.0"
CONF_SCENARIO: Final = "scenario_name"
CONF_PUZZLES: Final = "puzzles"
CONF_TARGET: Final = "target_state"
STORAGE_VERSION: Final = 1
SERVICE_SOLVE_PUZZLE: Final = "solve_puzzle"
SERVICE_RESET_GAME: Final = "reset_game"
STATUSES: Final = ["ready", "in_progress", "escaped"]
ATTR_CONFIG_ENTRY_ID: Final = "config_entry_id"
