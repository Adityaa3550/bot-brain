"""Turns Hindi and Kannada messages into simple English keywords, offline.

  "हॉस्टल से लाइब्रेरी"  ->  "from hostel library"     (Hindi script)
  "hostel se library"   ->  "from hostel library"     (Hindi in English letters)
  "ಹಾಸ್ಟೆಲ್‌ನಿಂದ ಲೈಬ್ರರಿಗೆ" ->  "from hostel to library"

WHY not translate everything: understand.py already knows how to read keywords. By
turning the important words into English first, one set of rules serves all languages.
In Hindi and Kannada the word for "from" or "to" comes AFTER the place, so it is moved
in front of it here.
"""
import re
import unicodedata

from campus_data import ALIASES, UNMAPPED

HINDI_PLACES = {
    "main gate": "मुख्य द्वार|मेन गेट|मुख्य गेट|प्रवेश द्वार|गेट",
    "admin block": "एडमिन ब्लॉक|प्रशासनिक भवन|प्रशासन|एडमिन|कार्यालय|ऑफिस",
    "library": "पुस्तकालय|लाइब्रेरी|लाइब्ररी",
    "auditorium": "ऑडिटोरियम|सभागार",
    "block a": "ब्लॉक ए|ए ब्लॉक",
    "block b": "ब्लॉक बी|बी ब्लॉक",
    "block c": "ब्लॉक सी|सी ब्लॉक",
    "block d": "ब्लॉक डी|डी ब्लॉक",
    "canteen": "कैंटीन|कैन्टीन|मेस|भोजनालय",
    "medical center": "मेडिकल सेंटर|मेडिकल सेन्टर|चिकित्सा केंद्र|मेडिकल|अस्पताल|क्लिनिक",
    "main hostel": "मेन हॉस्टल|मुख्य छात्रावास|हॉस्टल|होस्टल|छात्रावास",
    "sports ground": "खेल का मैदान|खेल मैदान|स्पोर्ट्स ग्राउंड|मैदान",
}
KANNADA_PLACES = {
    "main gate": "ಮುಖ್ಯ ದ್ವಾರ|ಮುಖ್ಯ ಗೇಟ್|ಮೇನ್ ಗೇಟ್|ಪ್ರವೇಶ ದ್ವಾರ|ಗೇಟ್",
    "admin block": "ಅಡ್ಮಿನ್ ಬ್ಲಾಕ್|ಆಡಳಿತ ಬ್ಲಾಕ್|ಆಡಳಿತ ಕಟ್ಟಡ|ಆಡಳಿತ ಕಚೇರಿ|ಅಡ್ಮಿನ್|ಕಚೇರಿ",
    "library": "ಗ್ರಂಥಾಲಯ|ಲೈಬ್ರರಿ",
    "auditorium": "ಸಭಾಂಗಣ|ಆಡಿಟೋರಿಯಂ",
    "block a": "ಬ್ಲಾಕ್ ಎ|ಎ ಬ್ಲಾಕ್",
    "block b": "ಬ್ಲಾಕ್ ಬಿ|ಬಿ ಬ್ಲಾಕ್",
    "block c": "ಬ್ಲಾಕ್ ಸಿ|ಸಿ ಬ್ಲಾಕ್",
    "block d": "ಬ್ಲಾಕ್ ಡಿ|ಡಿ ಬ್ಲಾಕ್",
    "canteen": "ಕ್ಯಾಂಟೀನ್|ಮೆಸ್",
    "medical center": "ಮೆಡಿಕಲ್ ಸೆಂಟರ್|ವೈದ್ಯಕೀಯ ಕೇಂದ್ರ|ಮೆಡಿಕಲ್|ಆಸ್ಪತ್ರೆ|ಕ್ಲಿನಿಕ್",
    "main hostel": "ಮುಖ್ಯ ಹಾಸ್ಟೆಲ್|ಮೇನ್ ಹಾಸ್ಟೆಲ್|ವಿದ್ಯಾರ್ಥಿ ನಿಲಯ|ವಸತಿ ನಿಲಯ|ಹಾಸ್ಟೆಲ್",
    "sports ground": "ಆಟದ ಮೈದಾನ|ಸ್ಪೋರ್ಟ್ಸ್ ಗ್ರೌಂಡ್|ಕ್ರೀಡಾಂಗಣ|ಮೈದಾನ",
}

# Beginnings of words, because Hindi and Kannada words change their endings.
HINDI_WORDS = {
    "nearest": "सबसे पास|सबसे नज़दीक|नज़दीक|निकटतम|पास में", "fastest": "सबसे तेज़|जल्दी", "about": "जानकारी|बारे|बताओ|बताइए",
    "timing": "समय|टाइम", "open": "खुल", "closed": "बंद", "hours": "कब", "where": "कहाँ|कहां",
    "hungry": "भूख|खाना|खाने|नाश्ता|चाय", "doctor": "बीमार|डॉक्टर|दवा|बुखार|चोट", "study": "पढ़|किताब",
    "another": "दूसर|वैकल्पिक|अलग", "compare": "तुलना", "help": "मदद", "hello": "नमस्ते|नमस्कार|हैलो",
    "thanks": "धन्यवाद|शुक्रिया", "back": "वापस|लौट", "then": "फिर|उसके बाद", "far": "दूर", "route": "रास्त|मार्ग",
    "go": "जाना|जाने|जाऊँ|चलना|पहुँच", "wheelchair": "व्हीलचेयर|बिना सीढ़ी",
}
KANNADA_WORDS = {
    "nearest": "ಹತ್ತಿರ|ಸಮೀಪ", "fastest": "ವೇಗ|ಬೇಗ", "about": "ಬಗ್ಗೆ|ಮಾಹಿತಿ",
    "timing": "ಸಮಯ|ಟೈಮ|ವೇಳೆ", "open": "ತೆರೆ|ಓಪನ್", "closed": "ಮುಚ್ಚ", "hours": "ಯಾವಾಗ", "where": "ಎಲ್ಲಿ",
    "hungry": "ಹಸಿವ|ಹಸಿದ|ಊಟ|ತಿಂಡಿ|ತಿನ್ನ|ಚಹಾ", "doctor": "ಹುಷಾರಿಲ್ಲ|ವೈದ್ಯ|ಡಾಕ್ಟರ್|ಔಷಧ|ಜ್ವರ", "study": "ಓದ|ಪುಸ್ತಕ",
    "another": "ಬೇರೆ|ಇನ್ನೊಂದು|ಪರ್ಯಾಯ", "compare": "ಹೋಲಿ", "help": "ಸಹಾಯ", "hello": "ನಮಸ್ಕಾರ|ನಮಸ್ತೆ|ಹಲೋ",
    "thanks": "ಧನ್ಯವಾದ", "back": "ವಾಪಸ್|ಹಿಂದಿರುಗ", "then": "ನಂತರ|ಆಮೇಲೆ", "far": "ದೂರ", "route": "ದಾರಿ|ಮಾರ್ಗ",
    "go": "ಹೋಗ", "wheelchair": "ವೀಲ್ಚೇರ್|ಗಾಲಿಕುರ್ಚಿ|ಮೆಟ್ಟಿಲಿಲ್ಲದ",
}
# Hindi typed in English letters. Whole words only.
ROMAN_WORDS = {
    "where": "kahan|kaha|kahaan", "hours": "kab", "open": "khulta|khulti|khula|khuli", "closed": "band",
    "hungry": "bhook|bhookh|bhukh|khana", "doctor": "bimar|beemar|dawai", "route": "rasta|raasta", "far": "door|dur",
    "go": "jana|jaana|jaane|jao", "then": "phir|fir", "nearest": "paas|pass", "another": "dusra|doosra",
    "timing": "samay",
}
# Seeing one of these shows that English letters are being used for Hindi.
ROMAN_CLUES = re.compile(r"\b(se|kahan|kaha|kahaan|kab|jana|jaana|hai|hain|mujhe|rasta|raasta|bhook|bhookh|kaise|phir|batao)\b")
ROMAN_FILLER = re.compile(r"\b(hai|hain|hoon|hun|hu|ka|ki|ke|ko|kaise|batao|bata|do|mein|main|mai|aur|kitna|kitni|chahiye|liye|se|tak)\b")

# The small word after a place, and the English word that goes in front instead.
HINDI_MARKERS = {"via": "होते हुए|से होकर|होकर", "from": "से", "at": "में|पर|के पास", "to": "तक|को|के लिए"}
ROMAN_MARKERS = {"via": "hote hue|se hokar", "from": "se", "to": "tak|ko|ke liye", "at": "me|mein|main|par|pe"}
KANNADA_ENDINGS = [("from", r"ಿಂದ$"), ("at", r"ಲ್ಲಿ"), ("to", r"(?:ಗೆ|ಕ್ಕೆ)$")]


def _plain(text):
    """Remove spelling differences that look the same on screen."""
    text = unicodedata.normalize("NFC", text.lower())
    text = re.sub("[\u200b-\u200d\u093c]", "", text)           # joiners and the Hindi dot
    text = text.replace("\u0901", "\u0902")                    # chandrabindu -> anusvara
    return re.sub(r"\s+", " ", re.sub(r"[.,!?;:|\u0964\"']", " ", text)).strip()


def _table(words):
    """{plain phrase: english} with the longest phrases first, so "मेन गेट" beats "गेट"."""
    pairs = [(_plain(phrase), english) for english, phrases in words.items() for phrase in phrases.split("|")]
    return dict(sorted(pairs, key=lambda pair: -len(pair[0])))


def _markers(markers):
    return "|".join(sorted((_plain(p) for group in markers.values() for p in group.split("|")), key=len, reverse=True))


ENGLISH_PLACES = _table({phrase: phrase for table in (ALIASES, UNMAPPED) for phrases in table.values() for phrase in phrases})
HINDI, KANNADA = _table(HINDI_PLACES), _table(KANNADA_PLACES)


def _swap_places(text, places, markers):
    """"PLACE से" -> "from PLACE". """
    lookup = {_plain(p): word for word, group in markers.items() for p in group.split("|")}
    pattern = rf"(?<!\S)({'|'.join(map(re.escape, places))})(?: ({_markers(markers)}))?(?!\S)"
    return re.sub(pattern, lambda m: f"{lookup.get(m[2], '')} {places[m[1]]}".strip(), text)


def _swap_kannada_places(text):
    """Kannada joins the ending to the place itself: ಲೈಬ್ರರಿಗೆ is "library" + "to"."""
    stems = {phrase.rstrip("\u0ccd"): english for phrase, english in KANNADA.items()}

    def swap(match):
        rest = match[0][len(match[1]):]
        word = "via" if match[2] else next((w for w, ending in KANNADA_ENDINGS if re.search(ending, rest)), "")
        return f"{word} {stems[match[1]]}".strip()
    longest_first = "|".join(map(re.escape, sorted(stems, key=len, reverse=True)))
    return re.sub(rf"(?<!\S)({longest_first})[\u0c80-\u0cff]*( ಮೂಲಕ)?(?!\S)", swap, text)


def _swap_words(text, words, ending):
    for phrase, english in _table(words).items():
        text = re.sub(rf"(?<!\S){re.escape(phrase)}{ending}(?!\S)", english, text)
    return text


def detect(message):
    """"hi" or "kn" from the letters used, otherwise None."""
    if re.search("[\u0900-\u097f]", message):
        return "hi"
    return "kn" if re.search("[\u0c80-\u0cff]", message) else None


def to_english(message):
    """English keywords for a Hindi or Kannada message. English is returned unchanged."""
    script = detect(message)
    if script is None:
        text = _plain(message)
        if not ROMAN_CLUES.search(text):
            return message
        text = _swap_places(text, ENGLISH_PLACES, ROMAN_MARKERS)
        return ROMAN_FILLER.sub(" ", _swap_words(text, ROMAN_WORDS, ""))
    text = _plain(message)
    if script == "hi":
        text = _swap_places(text, {**HINDI, **ENGLISH_PLACES}, HINDI_MARKERS)
        text = _swap_words(text, HINDI_WORDS, "[\u0900-\u097f]*")
    else:
        text = _swap_kannada_places(text)
        text = _swap_words(text, KANNADA_WORDS, "[\u0c80-\u0cff]*")
    # Words we do not know are dropped; the bot then asks for whatever is missing.
    return " ".join(word for word in text.split() if not detect(word))
