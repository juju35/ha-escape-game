# Escape Game — Agent Context

## Purpose
Escape games at home with Home Assistant: real sensors solve the puzzles, and your automations give the rewards.

## Architecture

```
custom_components/escape_game/
├── __init__.py       # Setup, unload, actions, removal of the storage
├── config_flow.py    # Setup and the options (puzzles)
├── sensor.py         # The sensors
├── engine.py         # The game: entities followed, puzzles solved, storage
├── diagnostics.py    # Counts only, nothing personal
├── const.py          # Constants, VERSION
├── services.yaml     # Fields of the actions
└── icons.json        # Icons of the sensors and of the actions
```

## Rules
- Read the root `CLAUDE.md` first.
- The diagnostics hold the number of puzzles, not their solutions.
- A puzzle is solved when its entity changes to the state expected. An entity already in that state when the game starts does not count: it has to leave it and come back.
- An action without `config_entry_id` works only when there is a single entry: never act on all of them.
