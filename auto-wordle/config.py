from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional


def _load_dotenv() -> None:
    """
    Minimal implementation to avoid external dependencies.
    I also wrote this to understand how load_dotenv might work
    """
    env_path = os.path.join(os.getcwd(), ".env")
    if not os.path.isfile(env_path):
        return
    try:
        with open(env_path, "r", encoding="utf-8") as f:
            for raw in f:
                line = raw.strip()
                if not line or line.startswith('#'):
                    continue
                if '=' not in line:
                    continue
                key, val = line.split('=', 1)
                key = key.strip()
                val = val.strip().strip('"').strip('\'')
                if key and key not in os.environ:
                    os.environ[key] = val
    except OSError:
        pass


_load_dotenv()


@dataclass(frozen=True)
class OpenRouterConfig:
    api_key: str
    model: str
    temperature: float
    max_tokens: Optional[int]
    json_mode: bool
    request_timeout_s: float
    top_p: Optional[float]


def get_openrouter_config() -> OpenRouterConfig:
    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    model = os.environ.get("OPENROUTER_MODEL", "openai/gpt-4o-mini").strip()

    temp_raw = os.environ.get("OPENROUTER_TEMPERATURE", "0.3").strip()
    try:
        temperature = float(temp_raw)
    except ValueError:
        temperature = 0.3

    mt_raw = os.environ.get("OPENROUTER_MAX_TOKENS", "").strip()
    max_tokens: Optional[int]
    if mt_raw.isdigit():
        max_tokens = int(mt_raw)
    else:
        max_tokens = None

    json_mode = os.environ.get("OPENROUTER_JSON", "true").lower() in {"1", "true", "yes"}

    timeout_raw = os.environ.get("OPENROUTER_TIMEOUT_S", "25").strip()
    try:
        request_timeout_s = float(timeout_raw)
    except ValueError:
        request_timeout_s = 25.0

    top_p_raw = os.environ.get("OPENROUTER_TOP_P", "").strip()
    try:
        top_p = float(top_p_raw) if top_p_raw else None
    except ValueError:
        top_p = None

    return OpenRouterConfig(
        api_key=api_key,
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        json_mode=json_mode,
        request_timeout_s=request_timeout_s,
        top_p=top_p,
    )
