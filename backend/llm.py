"""OPTIONAL helper: asks Gemini what a message means when the offline rules cannot tell.

It only returns an intent and place names, and every value is checked against our own
lists before use. It never writes the reply, so it cannot invent a route, distance,
building or timing. Without GEMINI_API_KEY this file does nothing.

Uses Python's built-in urllib, so there is no extra package to install.
"""
import json
import logging
import os
import urllib.request

from algorithms import ALGORITHMS
from campus_data import BUILDINGS

INTENTS = ["route", "compare", "info", "hours", "nearest", "alternative", "help", "small_talk"]
URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def understand_with_llm(message):
    """Return {"intent", "start", "goal", "algorithm"} with checked values, or None."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    prompt = (
        "Classify a message sent to a campus navigation chatbot. Reply with JSON only, with keys "
        f"intent (one of {INTENTS} or null), start and goal (each one of {list(BUILDINGS)} or null) "
        f"and algorithm (one of {list(ALGORITHMS)} or null). Use null when unsure. Never guess a place.\n"
        f"Message: {json.dumps(message)}"
    )
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json", "temperature": 0}}
    model = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")
    request = urllib.request.Request(
        URL.format(model=model), json.dumps(body).encode(),
        # The key travels in a header from the server; the browser never sees it.
        {"Content-Type": "application/json", "x-goog-api-key": key})
    try:
        with urllib.request.urlopen(request, timeout=6) as response:
            answer = json.load(response)
        return check(json.loads(answer["candidates"][0]["content"]["parts"][0]["text"]))
    except Exception as error:  # any failure simply means "stay offline"
        logging.warning("Gemini unavailable, using offline rules: %s", type(error).__name__)
        return None


def check(data):
    """Drop anything that is not on our own lists."""
    if not isinstance(data, dict) or data.get("intent") not in INTENTS:
        return None
    allowed = {"start": BUILDINGS, "goal": BUILDINGS, "algorithm": ALGORITHMS}
    clean = {key: data.get(key) if isinstance(data.get(key), str) and data.get(key) in names else None
             for key, names in allowed.items()}
    return {"intent": data["intent"], **clean}
