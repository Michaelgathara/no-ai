from __future__ import annotations

from typing import Protocol, Sequence

from wordle.wordle_engine import GuessResult

from .constraints import GameStateSummary


class BotStrategy(Protocol):
    def next_guess(self, state: GameStateSummary, candidates: Sequence[str]) -> str:
        ...


class FirstCandidateStrategy:
    def next_guess(self, state: GameStateSummary, candidates: Sequence[str]) -> str:
        if not candidates:
            raise ValueError("No candidates available")
        return candidates[0]


