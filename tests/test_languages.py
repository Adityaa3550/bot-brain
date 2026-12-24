"""Hindi, Kannada and Hindi typed in English letters."""
import string

import pytest

from chatbot import chat
from messages import LANGUAGES, MESSAGES

HOSTEL, LIBRARY, CANTEEN = "Main Hostel", "Library", "Canteen"


def route(start, goal):
    return dict(intent="route", status="ok", start=start, goal=goal)


MESSAGES_TO_TRY = [
    ("हॉस्टल से लाइब्रेरी का रास्ता बताओ", route(HOSTEL, LIBRARY)),
    ("मुझे मेन गेट से कैंटीन जाना है", route("Main Gate", CANTEEN)),
    ("लाइब्रेरी तक हॉस्टल से कैसे जाऊँ", route(HOSTEL, LIBRARY)),
    ("ब्लॉक सी से मेडिकल सेंटर", route("Academic Block C", "Medical Center")),
    ("मुझे पुस्तकालय जाना है", dict(intent="route", missing="start", goal=LIBRARY)),
    ("लाइब्रेरी कब खुलती है?", dict(intent="hours", goal=LIBRARY)),
    ("कैंटीन कहाँ है", dict(intent="info", goal=CANTEEN)),
    ("मैं हॉस्टल में हूँ, भूख लगी है", dict(intent="nearest", start=HOSTEL, goal=CANTEEN)),
    ("हॉस्टल से लाइब्रेरी फिर कैंटीन", route(HOSTEL, CANTEEN)),
    ("नमस्ते", dict(intent="small_talk")),
    ("मदद", dict(intent="help")),
    ("ಹಾಸ್ಟೆಲ್‌ನಿಂದ ಲೈಬ್ರರಿಗೆ ದಾರಿ", route(HOSTEL, LIBRARY)),
    ("ಮುಖ್ಯ ದ್ವಾರದಿಂದ ಕ್ಯಾಂಟೀನ್‌ಗೆ ಹೋಗಬೇಕು", route("Main Gate", CANTEEN)),
    ("ಹಾಸ್ಟೆಲಿನಿಂದ ಗ್ರಂಥಾಲಯಕ್ಕೆ", route(HOSTEL, LIBRARY)),
    ("ನಾನು ಗ್ರಂಥಾಲಯಕ್ಕೆ ಹೋಗಬೇಕು", dict(intent="route", missing="start", goal=LIBRARY)),
    ("ಲೈಬ್ರರಿ ಯಾವಾಗ ತೆರೆಯುತ್ತದೆ", dict(intent="hours", goal=LIBRARY)),
    ("ಕ್ಯಾಂಟೀನ್ ಎಲ್ಲಿದೆ", dict(intent="info", goal=CANTEEN)),
    ("ನಾನು ಹಾಸ್ಟೆಲ್‌ನಲ್ಲಿ ಇದ್ದೇನೆ, ಹಸಿವಾಗಿದೆ", dict(intent="nearest", start=HOSTEL, goal=CANTEEN)),
    ("ನಮಸ್ಕಾರ", dict(intent="small_talk")),
    ("hostel se library kaise jana hai", route(HOSTEL, LIBRARY)),
    ("canteen kahan hai", dict(intent="info", goal=CANTEEN)),
    ("library kab khulti hai", dict(intent="hours", goal=LIBRARY)),
]


@pytest.mark.parametrize("message,expected", MESSAGES_TO_TRY, ids=[str(i) for i in range(len(MESSAGES_TO_TRY))])
def test_understood(message, expected):
    reply = chat(message)
    assert {key: reply[key] for key in expected} == expected, reply["reply"]


def test_reply_uses_the_language_of_the_message():
    assert "मी" in chat("हॉस्टल से लाइब्रेरी")["reply"]
    assert "ಮೀ" in chat("ಹಾಸ್ಟೆಲ್‌ನಿಂದ ಲೈಬ್ರರಿಗೆ")["reply"]
    assert "about 7 min" in chat("hostel to library")["reply"]
    assert "मी" in chat("hostel to library", lang="hi")["reply"]


def test_stops_in_the_middle_are_kept():
    for message in ("hostel to library to canteen", "hostel to canteen via library", "हॉस्टल से लाइब्रेरी फिर कैंटीन",
                    "hostel, library, canteen", "from hostel go to library then canteen"):
        assert chat(message)["route"]["stops"] == [HOSTEL, LIBRARY, CANTEEN], message
    first = chat("hostel to library to canteen")
    assert chat("and the way back?", first["context"])["route"]["stops"] == [CANTEEN, LIBRARY, HOSTEL]
    assert chat("show it with bfs", first["context"])["route"]["stops"] == [HOSTEL, LIBRARY, CANTEEN]
    second = chat("take me to library then canteen")
    assert second["missing"] == "start"
    assert chat("hostel", second["context"])["route"]["stops"] == [HOSTEL, LIBRARY, CANTEEN]


def test_route_types_in_the_chat():
    assert "same walking speed" in chat("fastest route from hostel to library")["reply"]
    refused = chat("wheelchair route from hostel to library")
    assert refused["status"] == "no_step_data" and "route" not in refused
    again = chat(refused["options"][0]["message"], refused["context"])
    assert again["status"] == "ok" and again["route"]["prefer"] == "shortest"


def test_every_sentence_exists_in_every_language_with_the_same_blanks():
    for key, texts in MESSAGES.items():
        assert len(texts) == len(LANGUAGES) and all(texts), key
        blanks = [{name for _, name, _, _ in string.Formatter().parse(text) if name} for text in texts]
        assert all(names <= blanks[0] for names in blanks), key
