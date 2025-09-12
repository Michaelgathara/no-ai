from __future__ import annotations

from datetime import date
import random
from typing import Dict, List, Set, Optional


def _normalize_word(raw: str) -> Optional[str]:
    w = raw.strip().lower()
    if not w.isalpha():
        return None
    return w


class WordRepository:
    def __init__(self) -> None:
        self.allowed_by_length: Dict[int, Set[str]] = {}
        self.answers_by_length: Dict[int, List[str]] = {}

    def load_words(self, allowed_path: str, answers_path: str) -> None:
        allowed_by_length: Dict[int, Set[str]] = {}
        answers_by_length: Dict[int, List[str]] = {}

        with open(allowed_path, "r", encoding="utf-8") as allowed_file:
            for line in allowed_file:
                w = _normalize_word(line)
                if not w:
                    continue
                allowed_by_length.setdefault(len(w), set()).add(w)

        with open(answers_path, "r", encoding="utf-8") as answers_file:
            for line in answers_file:
                w = _normalize_word(line)
                if not w:
                    continue
                answers_by_length.setdefault(len(w), []).append(w)

        for length, answers in answers_by_length.items():
            allowed = allowed_by_length.setdefault(length, set())
            for w in answers:
                allowed.add(w)

        self.allowed_by_length = allowed_by_length
        self.answers_by_length = answers_by_length

    def get_allowed(self, length: int) -> Set[str]:
        return self.allowed_by_length.get(length, set())

    def get_answers(self, length: int) -> List[str]:
        return self.answers_by_length.get(length, [])

    def is_valid_guess(self, word: str, length: int) -> bool:
        if len(word) != length:
            return False
        if not word.isalpha():
            return False
        w = word.lower()
        return w in self.get_allowed(length)

    def choose_random_answer(
        self, length: int, rng: Optional[random.Random] = None
    ) -> str:
        answers = self.get_answers(length)
        if not answers:
            raise ValueError("no answers for length")
        r = rng or random
        return r.choice(answers)

    def choose_seeded_answer(self, length: int, seed: int | str) -> str:
        answers = self.get_answers(length)
        if not answers:
            raise ValueError("no answers for length")
        r = random.Random()
        r.seed(seed)
        return answers[r.randrange(0, len(answers))]

    def choose_daily_answer(
        self, length: int, epoch_date: date = date(2021, 6, 19)
    ) -> str:
        answers = self.get_answers(length)
        if not answers:
            raise ValueError("no answers for length")
        today = date.today()
        delta_days = (today - epoch_date).days
        idx = delta_days % len(answers)
        return answers[idx]
