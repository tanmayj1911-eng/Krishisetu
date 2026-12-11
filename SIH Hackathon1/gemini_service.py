"""Gemini client for the KrishiSetu assistant.

Design notes
------------
This talks to the Generative Language REST API with `urllib` instead of the
`google-genai` SDK, for one specific reason: the previous integration imported
the SDK at module scope, and `chatbot_service` is imported by `app.py`, so on
any machine without the package installed the *entire server* failed to start.
A chatbot enhancement should never be able to take down the marketplace. With
plain `urllib` there is nothing to install and nothing to fail at import.

Everything degrades instead of raising:
  - no key           -> `available()` is False, the assistant uses its rules
  - wrong model name -> tries the next candidate model, remembers which worked
  - network down     -> returns None with the reason recorded in `status()`

The failure reason is deliberately kept and exposed through `/api/chat/status`,
because the previous version swallowed every exception into `return None`,
which is why a dead model name looked identical to "no answer available".
"""
from __future__ import annotations

import json
import os
import ssl
import time
import urllib.error
import urllib.request

API_ROOT = "https://generativelanguage.googleapis.com/v1beta/models"

# Tried in order; the first that answers is cached for the process lifetime.
# `gemini-3.7-flash` (used previously) is not a real model — Gemini flash
# releases are 1.5 / 2.0 / 2.5 — so every call returned 404 and the assistant
# silently fell through to "I'm not sure about that one".
CANDIDATE_MODELS = [
    "gemini-2.0-flash",
    "gemini-2.5-flash",
    "gemini-flash-latest",
    "gemini-1.5-flash",
]

REQUEST_TIMEOUT = float(os.getenv("GEMINI_TIMEOUT", "12") or 12)
MAX_RETRIES = 2

_state = {
    "working_model": None,
    "last_error": None,
    "last_error_at": None,
    "last_success_at": None,
    "calls": 0,
    "failures": 0,
    "consecutive_failures": 0,
    "cooldown_until": 0.0,
}

# After repeated failures, stop calling out for a while. Without this, every
# message during an outage pays the full timeout across every candidate model,
# turning a dead key into a 30-second wait per question.
FAILURES_BEFORE_COOLDOWN = 3
COOLDOWN_SECONDS = 60


def api_key() -> str:
    return (os.getenv("GEMINI_API_KEY", "") or "").strip()


def configured_model() -> str:
    return (os.getenv("GEMINI_MODEL", "") or "").strip()


def available() -> bool:
    return bool(api_key())


def key_warning() -> str:
    """Flag a key that cannot work, rather than letting it fail as a 401."""
    key = api_key()
    if not key:
        return "GEMINI_API_KEY is not set, so the assistant is running on its built-in rules only."
    if not key.startswith("AIza"):
        return ("GEMINI_API_KEY does not look like a Google AI Studio key (those begin with 'AIza'). "
                "Generate one at aistudio.google.com/apikey — an OAuth or service-account credential "
                "will not authenticate against this endpoint.")
    if len(key) < 30:
        return "GEMINI_API_KEY looks too short to be valid."
    return ""


def _models_to_try() -> list[str]:
    ordered = []
    for name in [_state["working_model"], configured_model(), *CANDIDATE_MODELS]:
        if name and name not in ordered:
            ordered.append(name)
    return ordered


def _post(model: str, body: dict) -> dict:
    url = f"{API_ROOT}/{model}:generateContent"
    request = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key(),
        },
        method="POST",
    )
    context = ssl.create_default_context()
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT, context=context) as response:
        return json.loads(response.read().decode("utf-8"))


def _extract_text(payload: dict) -> str:
    """Pull the text out, tolerating multi-part and blocked responses."""
    candidates = payload.get("candidates") or []
    if not candidates:
        feedback = payload.get("promptFeedback") or {}
        if feedback.get("blockReason"):
            raise RuntimeError(f"blocked: {feedback['blockReason']}")
        return ""
    parts = ((candidates[0].get("content") or {}).get("parts") or [])
    return "".join(part.get("text", "") for part in parts).strip()


def generate(prompt: str, system_instruction: str = "", history: list[dict] | None = None,
             temperature: float = 0.4, max_tokens: int = 700) -> str | None:
    """Return model text, or None if the model could not be reached.

    `history` is a list of {"role": "user"|"model", "text": str}.
    """
    if not available():
        _state["last_error"] = "No GEMINI_API_KEY configured."
        return None

    if time.time() < _state["cooldown_until"]:
        # Still cooling off from a run of failures; answer from rules instead.
        return None

    contents = []
    for turn in (history or [])[-6:]:
        role = "model" if turn.get("role") == "model" else "user"
        text = str(turn.get("text", "")).strip()
        if text:
            contents.append({"role": role, "parts": [{"text": text[:2000]}]})
    contents.append({"role": "user", "parts": [{"text": prompt}]})

    body = {
        "contents": contents,
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
            "topP": 0.9,
        },
    }
    if system_instruction:
        body["systemInstruction"] = {"parts": [{"text": system_instruction}]}

    last_error = None
    for model in _models_to_try():
        for attempt in range(MAX_RETRIES):
            try:
                _state["calls"] += 1
                payload = _post(model, body)
                text = _extract_text(payload)
                if text:
                    _state["working_model"] = model
                    _state["last_success_at"] = time.time()
                    _state["last_error"] = None
                    _state["consecutive_failures"] = 0
                    _state["cooldown_until"] = 0.0
                    return text
                last_error = f"{model}: empty response"
                break
            except urllib.error.HTTPError as error:
                detail = ""
                try:
                    detail = json.loads(error.read().decode("utf-8")).get("error", {}).get("message", "")
                except Exception:
                    pass
                last_error = f"{model}: HTTP {error.code} {detail}".strip()
                # An auth or quota rejection is about the key, not the model,
                # so trying the other candidates just repeats the same failure.
                if error.code in (401, 403):
                    _record_failure(last_error, hard=True)
                    return None
                # 404 = this model name is wrong; 400 = malformed for this
                # model. Both are worth retrying against the next candidate.
                if error.code in (400, 404):
                    break
                if error.code == 429:
                    time.sleep(0.6 * (attempt + 1))
                    continue
                break
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                last_error = f"{model}: network error - {error}"
                time.sleep(0.3 * (attempt + 1))
            except (ValueError, RuntimeError) as error:
                last_error = f"{model}: {error}"
                break

    _record_failure(last_error or "Unknown Gemini failure.")
    return None


def _record_failure(message: str, hard: bool = False) -> None:
    _state["failures"] += 1
    _state["consecutive_failures"] += 1
    _state["last_error"] = message
    _state["last_error_at"] = time.time()
    if hard or _state["consecutive_failures"] >= FAILURES_BEFORE_COOLDOWN:
        _state["cooldown_until"] = time.time() + COOLDOWN_SECONDS


def status() -> dict:
    """Diagnostics for /api/chat/status, so a dead key is visible immediately."""
    return {
        "configured": available(),
        "model_in_use": _state["working_model"] or configured_model() or CANDIDATE_MODELS[0],
        "candidate_models": CANDIDATE_MODELS,
        "warning": key_warning(),
        "calls": _state["calls"],
        "failures": _state["failures"],
        "last_error": _state["last_error"],
        "consecutive_failures": _state["consecutive_failures"],
        "cooling_down": time.time() < _state["cooldown_until"],
        "cooldown_seconds_left": max(0, round(_state["cooldown_until"] - time.time())),
        "healthy": bool(_state["last_success_at"]) and _state["last_error"] is None,
        "note": "The assistant answers from its built-in rules whenever Gemini is unavailable, so the app stays usable without a key.",
    }


def self_test() -> dict:
    """One live call, for `python gemini_service.py` at the command line."""
    warning = key_warning()
    _state["cooldown_until"] = 0.0
    _state["consecutive_failures"] = 0
    reply = generate("Reply with exactly: OK", system_instruction="You are a test harness.", temperature=0)
    return {
        "key_present": available(),
        "key_warning": warning,
        "reply": reply,
        "working_model": _state["working_model"],
        "last_error": _state["last_error"],
        "verdict": "WORKING" if reply else "NOT WORKING",
    }


if __name__ == "__main__":
    import config

    config.load_env()
    result = self_test()
    print(json.dumps(result, indent=2, ensure_ascii=False))
