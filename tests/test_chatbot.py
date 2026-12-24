import pytest

import llm
from app import app
from chat_queries import QUERIES
from chatbot import chat


def failures(turns, expected):
    """Play the turns in order and list what is wrong with the last reply."""
    context = None
    for message in turns:
        reply = chat(message, context)
        context = reply["context"]
    wrong = [f"{key}: wanted {value!r}, got {reply[key]!r}"
             for key, value in expected.items() if key != "says" and reply[key] != value]
    wrong += [f"reply lacks {text!r}: {reply['reply']!r}"
              for text in expected.get("says", []) if text.lower() not in reply["reply"].lower()]
    return wrong


@pytest.mark.parametrize("turns,expected", QUERIES, ids=[" / ".join(t) for t, _ in QUERIES])
def test_query(turns, expected):
    assert not failures(turns, expected)


def test_questions_are_short_and_have_buttons():
    for message in ("take me to the library", "i need directions", "im hungry", "where is block A"):
        reply = chat(message)
        assert reply["options"] and reply["reply"].count("?") == 1


def test_every_button_is_understood():
    """Clicking any button must never lead to "I didn't understand"."""
    for turns, _ in QUERIES:
        context = None
        for message in turns:
            reply = chat(message, context)
            context = reply["context"]
        for button in reply["options"]:
            follow = chat(button["message"], context)
            assert follow["intent"] != "unknown" and follow["status"] != "unknown_place", button


def test_api_rejects_bad_input_without_crashing():
    client = app.test_client()
    for body in ([], {}, {"message": None}, {"message": 5}, {"message": "  "}, {"message": "x" * 501}):
        assert client.post("/chatbot", json=body).status_code == 400
    assert client.post("/chatbot", data="x").status_code == 400
    for context in ("x", [], {"start": "Hogwarts", "goal": ["a"], "intent": {}, "missing": 3}):
        assert client.post("/chatbot", json={"message": "hello", "context": context}).status_code == 200


def test_api_routes():
    client = app.test_client()
    assert client.get("/").status_code == 200
    assert client.get("/find_path?start=library&goal=CANTEEN").get_json()["distance"] == 500
    assert client.get("/find_path?start=nowhere&goal=Canteen").status_code == 400
    assert client.get("/find_path?start=Library&goal=Canteen&algo=XYZ").status_code == 400
    assert len(client.get("/compare").get_json()) == 3


def test_llm_answers_are_checked(monkeypatch):
    assert llm.check({"intent": "route", "start": "Hogwarts", "goal": "Library", "algorithm": "Magic"}) == {
        "intent": "route", "start": None, "goal": "Library", "algorithm": None}
    assert llm.check({"intent": "sing"}) is None
    monkeypatch.setattr("chatbot.understand_with_llm",
                        lambda m: {"intent": "route", "start": "Main Hostel", "goal": "Library", "algorithm": None})
    assert "580 m" in chat("mujhe kitaab chahiye")["reply"]


# Queries that failed when the finished bot was tried on messages it was not built around.
FIXED_LATER = [
    (["yo where can i grab a bite"], dict(intent="nearest", missing="start")),
    (["is the canteen open at 10pm"], dict(intent="hours", says=["closed at 10:00 PM"])),
    (["Hostel to Library", "how far is that"], dict(intent="route", status="ok", says=["580 m"])),
    (["is there a gym"], dict(status="unknown_place", says=["gym"])),
    (["block c to hostel then library"], dict(intent="route", says=["780 m"])),
    (["get me from admin to hostle avoiding block c"], dict(says=["I left that out"])),
]


@pytest.mark.parametrize("turns,expected", FIXED_LATER, ids=[" / ".join(t) for t, _ in FIXED_LATER])
def test_fixed_later(turns, expected):
    assert not failures(turns, expected)
