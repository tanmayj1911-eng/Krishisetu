"""Minimal .env loader for KrishiSetu.

Why this exists
---------------
The project reads configuration through `os.getenv` (Maps key, SMTP, UPAg,
Gemini) but nothing ever loaded the `.env` file, so those values only worked if
they were already exported in the shell. Adding `python-dotenv` would have
introduced the project's first hard third-party dependency; this is ~30 lines
of standard library that does the same job.

Call `load_env()` once at startup. Real environment variables always win over
the file, which is what a deployment expects.
"""
from __future__ import annotations

import os
from pathlib import Path

_LOADED = False


def load_env(path: str | Path | None = None) -> dict:
    """Read KEY=VALUE lines from .env into os.environ. Safe to call repeatedly."""
    global _LOADED
    env_path = Path(path) if path else Path(__file__).resolve().parent / ".env"
    loaded: dict[str, str] = {}
    if not env_path.exists():
        _LOADED = True
        return loaded
    try:
        raw = env_path.read_text(encoding="utf-8")
    except OSError:
        _LOADED = True
        return loaded
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        if key.startswith("export "):
            key = key[len("export "):].strip()
        value = value.strip()
        # Strip one matching pair of surrounding quotes.
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]
        if not key:
            continue
        loaded[key] = value
        # A real environment variable takes precedence over the file.
        os.environ.setdefault(key, value)
    _LOADED = True
    return loaded


def is_loaded() -> bool:
    return _LOADED
