from __future__ import annotations

import json
import random
from typing import List, Sequence

from .constraints import GameStateSummary
from .openrouter_client import (
    ChatCompletionRequest,
    ChatMessage,
    OpenRouterClient,
)
from .config import get_openrouter_config
from .strategies import BotStrategy, FirstCandidateStrategy


SYSTEM_PROMPT = (
    "You are playing Wordle. Return only a single lowercase guess of exact length 5. "
    "It must be one of the provided candidate words. Do not add commentary."
)

def _status_compact(status_seq: List) -> str:
    mapping = {"correct": "G", "present": "Y", "absent": "."}
    out = []
    for s in status_seq:
        key = getattr(s, "value", None) or str(s)
        if key in mapping:
            out.append(mapping[key])
        else:
            out.append(mapping.get(str(key).lower(), "."))
    return "".join(out)


def _build_user_prompt(state: GameStateSummary, candidates: Sequence[str]) -> str:
    history_lines: List[str] = []
    for guess, statuses in state.previous:
        history_lines.append(f"{guess} {_status_compact(statuses)}")

    k = 60
    pool = list(candidates)
    random.shuffle(pool)
    shown = pool[:k]

    lines: List[str] = []
    lines.append(f"Word length: {state.word_length}")
    lines.append(f"Attempts: {state.attempts_used}/{state.attempts_max}")
    if history_lines:
        lines.append("History:")
        lines.extend(history_lines)
    lines.append("Candidates:")
    lines.append(",".join(shown))
    lines.append("Respond with only one word from Candidates.")
    return "\n".join(lines)


class OpenRouterLLMStrategy(BotStrategy):
    def __init__(self, client: OpenRouterClient | None = None) -> None:
        self.client = client or OpenRouterClient()
        self.cfg = get_openrouter_config()
        self.fallback = FirstCandidateStrategy()

    def next_guess(self, state: GameStateSummary, candidates: Sequence[str]) -> str:
        if not candidates:
            raise ValueError("No candidates available")

        user_prompt = _build_user_prompt(state, candidates)

        response_format = None
        if self.cfg.json_mode:
            response_format = {"type": "json_object"}

        req = ChatCompletionRequest(
            model=self.cfg.model,
            messages=[
                ChatMessage(role="system", content=SYSTEM_PROMPT),
                ChatMessage(role="user", content=user_prompt),
            ],
            temperature=self.cfg.temperature,
            max_tokens=self.cfg.max_tokens,
            top_p=self.cfg.top_p,
            response_format=response_format,
        )

        try:
            resp = self.client.create_chat_completion(req)
            guess = self._parse_guess(resp.text, state.word_length)
            if guess and guess in candidates:
                return guess
        except Exception:
            pass

        return self.fallback.next_guess(state, candidates)

    def _parse_guess(self, text: str, n: int) -> str | None:
        t = text.strip()
        if not t:
            return None

        if t.startswith("{"):
            try:
                obj = json.loads(t)
                if isinstance(obj, dict):
                    g = obj.get("guess")
                    if isinstance(g, str) and len(g) == n and g.isalpha():
                        return g.lower()
            except json.JSONDecodeError:
                pass

        token = t.split()[0]
        token = "".join([c for c in token if c.isalpha()])
        if len(token) == n:
            return token.lower()
        return None
