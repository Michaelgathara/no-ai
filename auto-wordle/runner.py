from __future__ import annotations

from typing import List, Callable, Optional

from wordle.words import WordRepository
from wordle.wordle_engine import WordleGame, GuessResult

from .constraints import build_state_summary, filter_candidates
from .strategies import BotStrategy


class AutoPlayer:
    def __init__(self, strategy: BotStrategy, repo: WordRepository) -> None:
        self.strategy = strategy
        self.repo = repo

    def play(
        self,
        target: str,
        max_attempts: int = 6,
        hard_mode: bool = False,
        on_turn: Optional[Callable[[WordleGame, GuessResult], None]] = None,
    ) -> WordleGame:
        game = WordleGame(target_word=target, max_attempts=max_attempts, hard_mode=hard_mode)

        while not game.game_over:
            state = build_state_summary(game.history, game.max_attempts, game.word_length)
            all_allowed = sorted(self.repo.get_allowed(game.word_length))
            candidates: List[str] = filter_candidates(all_allowed, state)
            if not candidates:
                candidates = all_allowed

            guess = self.strategy.next_guess(state, candidates)
            result = game.submit_guess(guess)
            if on_turn is not None:
                on_turn(game, result)

        return game


