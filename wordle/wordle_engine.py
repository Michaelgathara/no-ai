from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Tuple


class LetterStatus(str, Enum):
    CORRECT = "correct"
    PRESENT = "present"
    ABSENT = "absent"


@dataclass(frozen=True)
class LetterFeedback:
    char: str
    status: LetterStatus


@dataclass(frozen=True)
class GuessResult:
    guess: str
    feedback: List[LetterFeedback]


class WordleGame:
    def __init__(
        self, target_word: str, max_attempts: int = 6, hard_mode: bool = False
    ) -> None:
        self.target_word = target_word.strip().lower()
        self.max_attempts = max_attempts
        self.hard_mode = hard_mode
        self.history: List[GuessResult] = []
        self.keyboard_status: Dict[str, LetterStatus] = {}
        self.is_won = False
        self.is_lost = False

    @property
    def word_length(self) -> int:
        return len(self.target_word)

    @property
    def attempts_remaining(self) -> int:
        return self.max_attempts - len(self.history)

    @property
    def game_over(self) -> bool:
        return self.is_won or self.is_lost

    def can_accept_input(self) -> bool:
        return not self.game_over

    def submit_guess(self, guess: str) -> GuessResult:
        if self.game_over:
            raise ValueError("game over")
        g = guess.strip().lower()
        if len(g) != self.word_length:
            raise ValueError("invalid length")
        if not g.isalpha():
            raise ValueError("invalid characters")
        if self.hard_mode:
            ok, msg = self.validate_hard_mode(g)
            if not ok:
                raise ValueError(msg or "hard mode violation")
        feedback = self.compute_feedback(g)
        result = GuessResult(guess=g, feedback=feedback)
        self.history.append(result)
        self.update_keyboard(feedback)
        if all(f.status is LetterStatus.CORRECT for f in feedback):
            self.is_won = True
        elif self.attempts_remaining <= 0:
            self.is_lost = True
        return result

    def validate_hard_mode(self, guess: str) -> Tuple[bool, str | None]:
        if not self.history:
            return True, None
        fixed_positions = [None] * self.word_length
        required_letters: Dict[str, int] = {}
        for past in self.history:
            for i, lf in enumerate(past.feedback):
                if lf.status is LetterStatus.CORRECT:
                    fixed_positions[i] = lf.char
                elif lf.status is LetterStatus.PRESENT:
                    required_letters[lf.char] = max(
                        required_letters.get(lf.char, 0) + 1, 1
                    )
        for i, ch in enumerate(guess):
            if fixed_positions[i] is not None and ch != fixed_positions[i]:
                return False, "must keep known letters fixed"
        for ch, count in required_letters.items():
            if guess.count(ch) < count:
                return False, "must include revealed letters"
        return True, None

    def compute_feedback(self, guess: str) -> List[LetterFeedback]:
        n = self.word_length
        feedback: List[LetterFeedback] = [
            LetterFeedback(char=guess[i], status=LetterStatus.ABSENT) for i in range(n)
        ]
        remaining: Dict[str, int] = {}
        for i in range(n):
            t = self.target_word[i]
            g = guess[i]
            if g == t:
                feedback[i] = LetterFeedback(char=g, status=LetterStatus.CORRECT)
            else:
                remaining[t] = remaining.get(t, 0) + 1
        for i in range(n):
            if feedback[i].status is LetterStatus.CORRECT:
                continue
            g = guess[i]
            if remaining.get(g, 0) > 0:
                feedback[i] = LetterFeedback(char=g, status=LetterStatus.PRESENT)
                remaining[g] = remaining[g] - 1
            else:
                feedback[i] = LetterFeedback(char=g, status=LetterStatus.ABSENT)
        return feedback

    def update_keyboard(self, feedback: List[LetterFeedback]) -> None:
        rank = {
            LetterStatus.ABSENT: 0,
            LetterStatus.PRESENT: 1,
            LetterStatus.CORRECT: 2,
        }
        for lf in feedback:
            prev = self.keyboard_status.get(lf.char)
            if prev is None or rank[lf.status] > rank[prev]:
                self.keyboard_status[lf.char] = lf.status
