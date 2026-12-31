"""Puzzle state engine for Escape Game."""

from __future__ import annotations

from typing import Any


class EscapeEngine:
    """Evaluates sensor-backed puzzles and tracks team solve progress."""

    def __init__(self, scenario: str, puzzles: list[dict[str, Any]] | None = None) -> None:
        self.scenario = scenario
        self.puzzles: list[dict[str, Any]] = list(puzzles or [])
        self.solved: set[str] = set()

    def evaluate(self, states: dict[str, str]) -> list[str]:
        """Check sensor states against puzzle target values and return newly solved IDs."""
        newly_solved: list[str] = []
        for puzzle in self.puzzles:
            pid = str(puzzle.get("id", ""))
            if not pid or pid in self.solved:
                continue
            entity_id = str(puzzle.get("entity_id", ""))
            target = str(puzzle.get("target_state", "on"))
            if entity_id and str(states.get(entity_id, "")) == target:
                self.solved.add(pid)
                newly_solved.append(pid)
        return newly_solved

    def mark_solved(self, puzzle_id: str) -> None:
        """Manually mark a puzzle solved."""
        self.solved.add(puzzle_id.strip())

    def reset(self) -> None:
        """Reset all solved puzzles."""
        self.solved.clear()

    def summary(self) -> dict[str, Any]:
        """Return solved count and game status."""
        total = len(self.puzzles)
        done = len(self.solved)
        status = "escaped" if total > 0 and done >= total else ("in_progress" if done > 0 else "ready")
        return {
            "solved_count": done,
            "total_puzzles": total,
            "game_status": status,
        }
