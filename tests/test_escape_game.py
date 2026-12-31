"""Tests for Escape Game."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENGINE_PATH = ROOT / "custom_components" / "escape_game" / "engine.py"


def _load_engine():
    ns: dict = {}
    exec(ENGINE_PATH.read_text(), ns)
    return ns["EscapeEngine"]


def test_escape_engine() -> None:
    engine_cls = _load_engine()
    engine = engine_cls(
        "Attic",
        [
            {"id": "clue1", "entity_id": "binary_sensor.drawer", "target_state": "on"},
            {"id": "clue2", "entity_id": "input_text.code", "target_state": "4242"},
        ],
    )
    assert engine.summary()["game_status"] == "ready"
    solved = engine.evaluate({"binary_sensor.drawer": "on", "input_text.code": "0000"})
    assert solved == ["clue1"]
    assert engine.summary()["game_status"] == "in_progress"
    engine.mark_solved("clue2")
    assert engine.summary()["game_status"] == "escaped"
    engine.reset()
    assert engine.summary()["solved_count"] == 0


def test_translations_and_manifest() -> None:
    manifest = json.loads((ROOT / "custom_components" / "escape_game" / "manifest.json").read_text())
    assert manifest["domain"] == "escape_game"
    assert len(list((ROOT / "custom_components" / "escape_game" / "translations").glob("*.json"))) == 22
