from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Set, Tuple

from wordle.wordle_engine import GuessResult, LetterFeedback, LetterStatus


@dataclass(frozen=True)
class GameStateSummary:
    previous: List[Tuple[str, List[LetterStatus]]]
    known_positions: Dict[int, str]
    present_letters: Dict[str, Set[int]]
    min_counts: Dict[str, int]
    absent_letters: Set[str]
    attempts_used: int
    attempts_max: int
    word_length: int


def build_state_summary(
    history: List[GuessResult], attempts_max: int, word_length: int
) -> GameStateSummary:
    known_positions: Dict[int, str] = {}
    present_letters: Dict[str, Set[int]] = {}
    absent_letters: Set[str] = set()
    min_counts: Dict[str, int] = {}

    previous: List[Tuple[str, List[LetterStatus]]] = []

    for result in history:
        status_list: List[LetterStatus] = [lf.status for lf in result.feedback]
        previous.append((result.guess, status_list))

        per_letter_correct: Dict[str, int] = {}
        per_letter_present: Dict[str, int] = {}
        per_letter_absent: Dict[str, int] = {}

        for idx, lf in enumerate(result.feedback):
            ch = lf.char
            if lf.status == LetterStatus.CORRECT:
                known_positions[idx] = ch
                per_letter_correct[ch] = per_letter_correct.get(ch, 0) + 1
            elif lf.status == LetterStatus.PRESENT:
                s = present_letters.get(ch)
                if s is None:
                    s = set()
                    present_letters[ch] = s
                s.add(idx)
                per_letter_present[ch] = per_letter_present.get(ch, 0) + 1
            else:
                per_letter_absent[ch] = per_letter_absent.get(ch, 0) + 1

        for ch in set(list(per_letter_correct.keys()) + list(per_letter_present.keys())):
            need = per_letter_correct.get(ch, 0) + per_letter_present.get(ch, 0)
            if need > 0:
                prev_need = min_counts.get(ch, 0)
                if need > prev_need:
                    min_counts[ch] = need

        for ch, cnt_abs in per_letter_absent.items():
            if ch not in per_letter_correct and ch not in per_letter_present:
                absent_letters.add(ch)

    attempts_used = len(history)

    return GameStateSummary(
        previous=previous,
        known_positions=known_positions,
        present_letters=present_letters,
        min_counts=min_counts,
        absent_letters=absent_letters,
        attempts_used=attempts_used,
        attempts_max=attempts_max,
        word_length=word_length,
    )


def word_satisfies_constraints(word: str, s: GameStateSummary) -> bool:
    if len(word) != s.word_length:
        return False

    for idx, ch in s.known_positions.items():
        if word[idx] != ch:
            return False

    for ch in s.absent_letters:
        if ch in word:
            return False

    for ch, excluded_positions in s.present_letters.items():
        if ch not in word:
            return False
        for idx in excluded_positions:
            if word[idx] == ch:
                return False

    if s.min_counts:
        counts: Dict[str, int] = {}
        for ch in word:
            counts[ch] = counts.get(ch, 0) + 1
        for ch, need in s.min_counts.items():
            if counts.get(ch, 0) < need:
                return False

    for guess, statuses in s.previous:
        if not _consistent_with_feedback(word, guess, statuses):
            return False

    return True


def _consistent_with_feedback(
    candidate: str, guess: str, statuses: List[LetterStatus]
) -> bool:
    for i, st in enumerate(statuses):
        if st == LetterStatus.CORRECT and candidate[i] != guess[i]:
            return False

    required: Dict[str, int] = {}
    banned_positions: Dict[str, Set[int]] = {}
    for i, st in enumerate(statuses):
        ch = guess[i]
        if st == LetterStatus.CORRECT:
            required[ch] = required.get(ch, 0) + 1
        elif st == LetterStatus.PRESENT:
            required[ch] = required.get(ch, 0) + 1
            s = banned_positions.get(ch)
            if s is None:
                s = set()
                banned_positions[ch] = s
            s.add(i)

    cand_counts: Dict[str, int] = {}
    for ch in candidate:
        cand_counts[ch] = cand_counts.get(ch, 0) + 1
    for ch, need in required.items():
        if cand_counts.get(ch, 0) < need:
            return False

    for ch, idxs in banned_positions.items():
        for i in idxs:
            if candidate[i] == ch:
                return False

    for i, st in enumerate(statuses):
        if st == LetterStatus.ABSENT:
            ch = guess[i]
            need = required.get(ch, 0)
            if cand_counts.get(ch, 0) > need:
                return False

    return True


def filter_candidates(all_words: List[str], s: GameStateSummary) -> List[str]:
    return [w for w in all_words if word_satisfies_constraints(w, s)]


