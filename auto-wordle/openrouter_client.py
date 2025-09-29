from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from .config import OpenRouterConfig, get_openrouter_config


OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"


@dataclass
class ChatMessage:
    role: str
    content: str


@dataclass
class ChatCompletionRequest:
    model: str
    messages: List[ChatMessage]
    temperature: float
    max_tokens: Optional[int]
    top_p: Optional[float]
    response_format: Optional[Dict[str, Any]]


@dataclass
class ChatCompletionResponse:
    text: str
    raw: Dict[str, Any]
    usage: Optional[Dict[str, Any]]


class OpenRouterClient:
    def __init__(self, cfg: Optional[OpenRouterConfig] = None) -> None:
        self.cfg = cfg or get_openrouter_config()

    def _headers(self) -> Dict[str, str]:
        headers = {
            "Content-Type": "application/json",
        }
        if self.cfg.api_key:
            headers["Authorization"] = f"Bearer {self.cfg.api_key}"
        # Optional metadata headers are fine to omit
        return headers

    def create_chat_completion(self, req: ChatCompletionRequest) -> ChatCompletionResponse:
        payload: Dict[str, Any] = {
            "model": req.model,
            "messages": [
                {"role": m.role, "content": m.content} for m in req.messages
            ],
            "temperature": req.temperature,
        }
        if req.max_tokens is not None:
            payload["max_tokens"] = req.max_tokens
        if req.top_p is not None:
            payload["top_p"] = req.top_p

        if req.response_format is not None:
            payload["response_format"] = req.response_format

        data = json.dumps(payload).encode("utf-8")
        request = urllib.request.Request(OPENROUTER_ENDPOINT, data=data, headers=self._headers())

        timeout = self.cfg.request_timeout_s
        start = time.time()
        try:
            with urllib.request.urlopen(request, timeout=timeout) as resp:
                body = resp.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            try:
                body = e.read().decode("utf-8")
            except Exception:
                body = "{}"
            raise RuntimeError(f"OpenRouter HTTPError {e.code}: {body}")
        except urllib.error.URLError as e:
            raise RuntimeError(f"OpenRouter URLError: {e}")

        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            raise RuntimeError("OpenRouter returned non-JSON response")

        text = _extract_text(parsed)
        usage = parsed.get("usage") if isinstance(parsed, dict) else None
        return ChatCompletionResponse(text=text, raw=parsed, usage=usage)


def _extract_text(resp: Dict[str, Any]) -> str:
    # Follows OpenAI-style Chat Completions shape used by OpenRouter
    try:
        choices = resp.get("choices", [])
        if not choices:
            return ""
        message = choices[0].get("message", {})
        return str(message.get("content", ""))
    except Exception:
        return ""


