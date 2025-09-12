from __future__ import annotations

import os
import sys
from typing import Dict, List

from .wordle_engine import GuessResult, LetterFeedback, LetterStatus


class TerminalRenderer:
    def __init__(
        self,
        use_color: bool = True,
        color_blind: bool = False,
        show_keyboard: bool = True,
    ) -> None:
        self.use_color = use_color and self._supports_color()
        self.color_blind = color_blind
        self.show_keyboard = show_keyboard

    def _supports_color(self) -> bool:
        if os.environ.get("NO_COLOR") is not None:
            return False
        return sys.stdout.isatty()

    def clear_screen(self) -> None:
        if not self.use_color:
            print()
            return
        sys.stdout.write("\033[2J\033[H")
        sys.stdout.flush()

    def render_board(
        self,
        history: List[GuessResult],
        word_length: int,
        attempts_used: int,
        max_attempts: int,
    ) -> None:
        print(f"Attempts: {len(history)}/{max_attempts}")
        for result in history:
            print(self.render_feedback_line(result))
        for _ in range(max_attempts - len(history)):
            print(self._render_placeholder_row(word_length))

    def render_keyboard(self, status_map: Dict[str, LetterStatus]) -> None:
        rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"]
        for r in rows:
            styled = []
            for ch in r:
                st = status_map.get(ch, None)
                styled.append(self._style_key(ch, st))
            print(" ".join(styled))

    def render_feedback_line(self, result: GuessResult) -> str:
        tokens = []
        for lf in result.feedback:
            tokens.append(self._style_token(lf))
        return " ".join(tokens)

    def render_message(self, msg: str, kind: str = "info") -> None:
        if not self.use_color:
            print(msg)
            return
        if kind == "error":
            prefix = "\033[1;31m"
        elif kind == "success":
            prefix = "\033[1;32m"
        else:
            prefix = "\033[1m"
        print(f"{prefix}{msg}\033[0m")

    def render_end_screen(
        self, won: bool, target_word: str, attempts_used: int
    ) -> None:
        if won:
            self.render_message(f"You won in {attempts_used} attempts!", kind="success")
        else:
            self.render_message(
                f"You lost. The word was '{target_word}'.", kind="error"
            )

    def _style_key(self, ch: str, status: LetterStatus | None) -> str:
        if status is None or not self.use_color:
            return ch.upper()
        bg = self._bg_for_status(status)
        return f"{bg}{ch.upper()}\033[0m"

    def _style_token(self, lf: LetterFeedback) -> str:
        if not self.use_color:
            if lf.status is LetterStatus.CORRECT:
                return f"[{lf.char.upper()}]"
            if lf.status is LetterStatus.PRESENT:
                return f"({lf.char.upper()})"
            return lf.char.upper()
        bg = self._bg_for_status(lf.status)
        return f"{bg} {lf.char.upper()} \033[0m"

    def _bg_for_status(self, status: LetterStatus) -> str:
        if self.color_blind:
            if status is LetterStatus.CORRECT:
                return "\033[44;97m"
            if status is LetterStatus.PRESENT:
                return "\033[45;97m"
            return "\033[100;97m"
        if status is LetterStatus.CORRECT:
            return "\033[42;97m"
        if status is LetterStatus.PRESENT:
            return "\033[43;97m"
        return "\033[100;97m"

    def _render_placeholder_row(self, word_length: int) -> str:
        if not self.use_color:
            return "-" * (word_length * 3 - (word_length - 1))
        cells = []
        for _ in range(word_length):
            cells.append(f"\033[100;97m   \033[0m")
        return " ".join(cells)
