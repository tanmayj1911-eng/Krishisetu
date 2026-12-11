"""Detect what language and script a farmer actually typed in.

The three cases that matter on this platform are Devanagari Hindi
("मिट्टी की उर्वरता कैसे बढ़ाएं?"), romanised Hindi/Hinglish
("Khet ki gunvata kaise badhaye?") and English. Hinglish is the hard one: it is
Latin script but Hindi grammar, and it is what most users actually type.

Detection is by function words rather than a word list of nouns, because
function words (kaise, kya, hai, mera, kab, kitna) are what reliably separate
Hindi grammar from English grammar even when the sentence is full of English
technical nouns — "Fasal ki quality kaise improve kare?" is Hinglish despite
"quality" and "improve" being English.

Standard library only.
"""
from __future__ import annotations

import re

DEVANAGARI = re.compile(r"[\u0900-\u097F]")

# Romanised Hindi/Marathi function words. Deliberately grammar words, not nouns.
HINGLISH_MARKERS = {
    "kaise", "kaisa", "kaisi", "kya", "kyu", "kyun", "kyon", "kab", "kahan", "kaha",
    "kitna", "kitni", "kitne", "kaun", "konsa", "kounsa", "hai", "hain", "he", "ho",
    "hoga", "hogi", "hota", "hoti", "hote", "tha", "thi", "the", "karna", "kare",
    "karein", "karu", "karun", "kar", "karke", "mera", "meri", "mere", "aapka",
    "aapki", "tumhara", "apna", "apni", "hamara", "nahi", "nahin", "haan", "acha",
    "accha", "bata", "batao", "bataye", "bataiye", "chahiye", "chaiye", "sakta",
    "sakti", "sakte", "milega", "milegi", "mila", "dena", "lena", "jaye", "jayega",
    "badhaye", "badhana", "badhaen", "banaye", "banana", "lagta", "lagti", "matlab",
    "arth", "ka", "ki", "ke", "ko", "se", "me", "mein", "par", "aur", "ya", "bhi",
    "liye", "wala", "wali", "yeh", "ye", "woh", "vo", "iska", "uska", "abhi", "phir",
}

# Words that look like markers but are ordinary English; excluded to avoid
# misreading plain English sentences as Hinglish.
_AMBIGUOUS = {"he", "me", "the", "par", "ho", "hai"}

HINDI_HINT_WORDS = {
    "fasal", "kheti", "khet", "kisan", "mandi", "bhav", "daam", "beej", "khad",
    "sinchai", "mitti", "paani", "upaj", "gunvata", "gunvatta", "bechna", "kharidna",
    "paisa", "bhugtan", "gaadi", "bhandaran", "keeda", "keet", "rog", "urvarta",
}


def detect(message: str) -> dict:
    """Return the language, script and a speech-synthesis locale."""
    text = (message or "").strip()
    if not text:
        return _result("en", "latin", "en-IN", 0.0)

    devanagari_chars = len(DEVANAGARI.findall(text))
    letters = len(re.findall(r"[^\W\d_]", text, flags=re.UNICODE))
    if devanagari_chars and letters and devanagari_chars / letters >= 0.30:
        return _result("hi", "devanagari", "hi-IN", round(devanagari_chars / letters, 2))

    words = re.findall(r"[a-z]+", text.lower())
    if not words:
        return _result("en", "latin", "en-IN", 0.0)

    strong = {word for word in words if word in HINGLISH_MARKERS and word not in _AMBIGUOUS}
    hints = {word for word in words if word in HINDI_HINT_WORDS}
    weak = {word for word in words if word in _AMBIGUOUS}

    # One unambiguous Hindi function word or crop word is enough on a short
    # query; ambiguous ones only count when something else already points Hindi.
    score = len(strong) + len(hints) + (len(weak) if (strong or hints) else 0)
    if score >= 1:
        ratio = round(min(1.0, score / max(1, len(words))), 2)
        return _result("hinglish", "latin", "hi-IN", ratio)

    return _result("en", "latin", "en-IN", 0.0)


def _result(language: str, script: str, speech_locale: str, confidence: float) -> dict:
    labels = {"hi": "Hindi (Devanagari)", "hinglish": "Hinglish (romanised Hindi)", "en": "English"}
    return {
        "language": language,
        "label": labels[language],
        "script": script,
        "speech_locale": speech_locale,
        "confidence": confidence,
    }


def reply_instruction(detection: dict) -> str:
    """The wording rule handed to the model, so the reply mirrors the question."""
    return {
        "hi": "The user wrote in Hindi using Devanagari script. Reply ONLY in Hindi in Devanagari script. Do not use romanised Hindi.",
        "hinglish": "The user wrote in Hinglish (Hindi words spelled in English letters). Reply in the SAME Hinglish style, using English letters, not Devanagari. Keep common English words like quality, market, price as they are.",
        "en": "The user wrote in English. Reply in simple, clear English.",
    }[detection["language"]]
