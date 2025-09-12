from __future__ import annotations

import argparse
import sys
from typing import Optional

from .words import WordRepository
from .wordle_engine import WordleGame
from .renderer_terminal import TerminalRenderer


def parse_args(argv: Optional[list[str]] = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(prog="wordle")
    p.add_argument("--length", "-l", type=int, default=5)
    p.add_argument("--attempts", "-a", type=int, default=6)
    p.add_argument("--hard", "-H", action="store_true")
    group = p.add_mutually_exclusive_group()
    group.add_argument("--daily", action="store_true")
    group.add_argument("--seed", type=str)
    p.add_argument("--no-color", action="store_true")
    p.add_argument("--color-blind", action="store_true")
    p.add_argument("--answers-file", type=str, default="wordle/data/valid-answers.txt")
    p.add_argument("--words-file", type=str, default="wordle/data/valid-words.txt")
    return p.parse_args(argv)


def build_target_word(
    repo: WordRepository, length: int, daily: bool, seed: Optional[str]
) -> str:
    if daily:
        return repo.choose_daily_answer(length)
    if seed is not None:
        return repo.choose_seeded_answer(length, seed)
    return repo.choose_random_answer(length)


def run_game(args: argparse.Namespace) -> int:
    repo = WordRepository()
    repo.load_words(args.words_file, args.answers_file)
    target = build_target_word(repo, args.length, args.daily, args.seed)
    game = WordleGame(
        target_word=target, max_attempts=args.attempts, hard_mode=args.hard
    )
    renderer = TerminalRenderer(
        use_color=not args.no_color, color_blind=args.color_blind
    )

    try:
        while not game.game_over:
            renderer.clear_screen()
            renderer.render_board(
                game.history, game.word_length, len(game.history), game.max_attempts
            )
            if renderer.show_keyboard:
                renderer.render_keyboard(game.keyboard_status)
            print()
            guess = input(f"Enter a {game.word_length}-letter word: ").strip().lower()
            if guess in {":q", ":quit", ":exit"}:
                print("Goodbye")
                return 1
            if not guess.isalpha() or len(guess) != game.word_length:
                renderer.render_message("Invalid guess.", kind="error")
                input("Press Enter to continue...")
                continue
            if not repo.is_valid_guess(guess, game.word_length):
                renderer.render_message("Not in word list.", kind="error")
                input("Press Enter to continue...")
                continue
            try:
                result = game.submit_guess(guess)
            except ValueError as e:
                renderer.render_message(str(e), kind="error")
                input("Press Enter to continue...")
                continue
        renderer.clear_screen()
        renderer.render_board(
            game.history, game.word_length, len(game.history), game.max_attempts
        )
        if renderer.show_keyboard:
            renderer.render_keyboard(game.keyboard_status)
        renderer.render_end_screen(game.is_won, game.target_word, len(game.history))
        return 0 if game.is_won else 2
    except KeyboardInterrupt:
        print("\nInterrupted")
        return 130


def main() -> None:
    args = parse_args()
    code = run_game(args)
    sys.exit(code)


if __name__ == "__main__":
    main()
