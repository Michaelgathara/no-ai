from __future__ import annotations

import argparse
import sys
from typing import Optional

from wordle.words import WordRepository
from wordle.renderer_terminal import TerminalRenderer

from .llm_strategy import OpenRouterLLMStrategy
from .runner import AutoPlayer


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="auto-wordle")
    p.add_argument("--length", "-l", type=int, default=5)
    p.add_argument("--attempts", "-a", type=int, default=6)
    p.add_argument("--hard", "-H", action="store_true")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--daily", action="store_true")
    g.add_argument("--seed", type=str)
    p.add_argument("--answers-file", type=str, default="wordle/data/valid-answers.txt")
    p.add_argument("--words-file", type=str, default="wordle/data/valid-words.txt")
    return p.parse_args(argv)


def build_target_word(repo: WordRepository, length: int, daily: bool, seed: Optional[str]) -> str:
    if daily:
        return repo.choose_daily_answer(length)
    if seed is not None:
        return repo.choose_seeded_answer(length, seed)
    return repo.choose_random_answer(length)


def run_game(args: argparse.Namespace) -> int:
    repo = WordRepository()
    repo.load_words(args.words_file, args.answers_file)
    target = build_target_word(repo, args.length, args.daily, args.seed)
    strategy = OpenRouterLLMStrategy()
    player = AutoPlayer(strategy=strategy, repo=repo)
    renderer = TerminalRenderer()

    def on_turn(game, result):
        renderer.clear_screen()
        renderer.render_board(
            game.history, game.word_length, len(game.history), game.max_attempts
        )
        if renderer.show_keyboard:
            renderer.render_keyboard(game.keyboard_status)
        print()

    game = player.play(
        target,
        max_attempts=args.attempts,
        hard_mode=args.hard,
        on_turn=on_turn,
    )
    renderer.clear_screen()
    renderer.render_board(
        game.history, game.word_length, len(game.history), game.max_attempts
    )
    if renderer.show_keyboard:
        renderer.render_keyboard(game.keyboard_status)
    result = "WIN" if game.is_won else "LOSS"
    print(f"{result} in {len(game.history)} attempts. Target: {game.target_word}")
    return 0 if game.is_won else 2


def main() -> None:
    args = parse_args()
    code = run_game(args)
    sys.exit(code)


if __name__ == "__main__":
    main()


