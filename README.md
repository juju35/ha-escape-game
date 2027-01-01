# ha-escape-game

<!-- ha-marketplace:exclude-start -->
[![Marketplace](https://img.shields.io/badge/Marketplace-Custom-41BDF5.svg)](https://www.home-assistant.io/integrations/marketplace/)
[![HACS Validation](https://github.com/juju35/ha-escape-game/actions/workflows/hacs.yml/badge.svg)](https://github.com/juju35/ha-escape-game/actions/workflows/hacs.yml)
[![Validate](https://github.com/juju35/ha-escape-game/actions/workflows/validate.yml/badge.svg)](https://github.com/juju35/ha-escape-game/actions/workflows/validate.yml)
[![Lint](https://github.com/juju35/ha-escape-game/actions/workflows/lint.yml/badge.svg)](https://github.com/juju35/ha-escape-game/actions/workflows/lint.yml)
[![Release](https://img.shields.io/github/v/release/juju35/ha-escape-game)](https://github.com/juju35/ha-escape-game/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/juju35/ha-escape-game/blob/main/LICENSE)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/julienstep9)
<!-- ha-marketplace:exclude-end -->

<p align="center"><img src="https://raw.githubusercontent.com/juju35/ha-escape-game/main/custom_components/escape_game/brand/icon.png" alt="Escape Game" width="120"></p>

<p align="center">💛 <b>Free and open source.</b> Support my work with a coffee or a <a href="https://github.com/juju35/ha-escape-game">star on GitHub ⭐</a><br>
<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="36"></a></p>

Escape games at home with Home Assistant: real sensors solve the puzzles, and your automations give the rewards.

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-escape-game&category=integration)

## Features

- **A puzzle is an entity and a state**: a drawer opened, a code typed, a book lifted
- **Solved once, solved for good**: closing the drawer again does not undo it
- **The game survives a restart** of Home Assistant
- **Several games**, each with its own puzzles
- Everything stays in your home
- 22 languages, diagnostics without personal data

## Prerequisites

- Home Assistant 2025.8.0 or newer
- Entities to solve the puzzles: a contact sensor, a button, a text or number helper…

<!-- ha-marketplace:exclude-start -->
## Installation

### Via the Marketplace (recommended)

Click the button below to add the repository directly:

[![Open your Home Assistant instance and open a repository inside the Marketplace.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=juju35&repository=ha-escape-game&category=integration)

Then click **Install** and restart Home Assistant.

Or manually:

1. Go to **Settings → Marketplace → Add from link**
2. Paste `https://github.com/juju35/ha-escape-game`
3. Select **Integration** and click **Add**
4. Click **Install** and restart Home Assistant

### Manual

1. Download `escape_game.zip` from the [latest release](https://github.com/juju35/ha-escape-game/releases/latest)
2. Extract it into `/config/custom_components/escape_game/`
3. Restart Home Assistant
<!-- ha-marketplace:exclude-end -->

## Configuration

Go to **Settings → Devices & services → Add integration** and search for **Escape Game**.

Give a name to the game, then open its options (**Configure**) to add puzzles: a name, an entity and the state that solves it. Until then the game has no puzzle.

### Sensors

| Sensor | Description |
|---|---|
| Solved puzzles | Number of puzzles solved |
| Puzzles | Number of puzzles of the game |
| Game status | `ready`, `in_progress` or `escaped` |

### Actions

| Action | Field | Required | Description |
|---|---|---|---|
| `escape_game.solve_puzzle` | `puzzle` | yes | Name of the puzzle, in upper or lower case |
| | `config_entry_id` | with several games | The game |
| `escape_game.reset_game` | `config_entry_id` | with several games | The game to start again |

Lights and sounds are the work of your automations:

```yaml
triggers:
  - trigger: state
    entity_id: sensor.attic_game_status
    to: escaped
actions:
  - action: light.turn_on
    target:
      entity_id: light.attic
    data:
      effect: rainbow
```

## How it works

A puzzle is solved when its entity changes to the state expected. An entity already in that state when the game starts does not count: it has to leave it and come back. A change of its battery, or its return after being unavailable, does not count either.

The diagnostics hold the number of puzzles, not their solutions.

To debug:

```yaml
logger:
  default: warning
  logs:
    custom_components.escape_game: debug
```

## Development

```bash
pip install -r requirements_test.txt
uvx ruff check .
uvx ruff format --check .
pytest
```

The CI runs the tests on the latest Home Assistant and on 2025.8.0, the oldest supported.

### Releasing

1. Bump `version` in `custom_components/escape_game/manifest.json` and `VERSION` in `custom_components/escape_game/const.py`
2. Add a `## <version> - <date>` section at the top of [CHANGELOG.md](https://github.com/juju35/ha-escape-game/blob/main/CHANGELOG.md)
3. Merge to `main`, then run the **Release** workflow by hand (`gh workflow run release.yml`)

## Translations

The integration follows the language of Home Assistant. Currently supported:

| Language | Code |
|---|---|
| Français | `fr` |
| English | `en` |
| Deutsch | `de` |
| Español | `es` |
| Српски (Serbian, Cyrillic) | `sr` |
| Srpski (Serbian, Latin) | `sr-Latn` |
| Italiano | `it` |
| Nederlands | `nl` |
| Português (Portugal) | `pt` |
| Polski | `pl` |
| Română | `ro` |
| Dansk | `da` |
| Svenska | `sv` |
| Български | `bg` |
| Русский | `ru` |
| Українська | `uk` |
| Magyar | `hu` |
| Slovenčina | `sk` |
| Čeština | `cs` |
| Slovenščina | `sl` |
| Latviešu | `lv` |
| Ελληνικά | `el` |

Contributions for additional languages are welcome!

## License

[MIT](https://github.com/juju35/ha-escape-game/blob/main/LICENSE)

## Support

If you find this project useful, you can support its development:

<a href="https://buymeacoffee.com/julienstep9"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me a Coffee" height="50"></a>
