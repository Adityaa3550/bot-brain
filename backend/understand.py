"""Turns a typed message into an intent plus places. Works fully offline.

  text -> English keywords -> words -> fix typos -> find places -> give each a role (start or goal) -> intent

It never answers anything itself, so it cannot invent campus facts.
"""
import re
from dataclasses import dataclass, field

from campus_data import ALIASES, AMBIGUOUS, FACILITIES, UNMAPPED
from languages import to_english

# --- Vocabulary -------------------------------------------------------------

ALGORITHM_PATTERNS = {
    "A*": r"\ba\s?\*|\ba[- ]?star\b",
    "BFS": r"\bbfs\b|\bbreadth[- ]first(?: search)?\b",
    "DFS": r"\bdfs\b|\bdepth[- ]first(?: search)?\b",
    "UCS": r"\bucs\b|\buniform[- ]cost(?: search)?\b",
}

COMPARE_WORDS = {"compare", "comparison", "versus", "vs"}
ALTERNATIVE_WORDS = {"alternative", "alternate", "another", "different", "alternatives"}
HOURS_WORDS = {"hours", "hour", "timing", "timings", "open", "opens", "opening", "close", "closes", "closed", "closing"}
NEAREST_WORDS = {"nearest", "closest", "nearby"}
INFO_WORDS = {"about", "info", "information", "services", "service", "facilities", "describe", "details", "where"}
ROUTE_WORDS = {"route", "path", "way", "direction", "directions", "navigate", "reach", "far", "distance",
               "walk", "walking", "go", "going", "get", "take", "shortest", "fastest", "guide", "long", "between", "lost"}
REVERSE_WORDS = {"back", "return", "reverse"}
FOLLOW_UP = re.compile(r"\b(what about|how about|instead|and (?:from|to|the|for)|now (?:from|to|with))\b|^and\b")
GREETINGS = {"hi", "hello", "hey", "hii", "namaste", "yo", "morning", "afternoon", "evening"}
THANKS = {"thanks", "thank", "thx", "ty", "bye", "goodbye", "cool", "ok", "okay", "great", "nice"}
HELP = re.compile(r"\bhelp\b|what can you do|what do you do|how (?:does this|do i use|do you) work|who are you|what are you")

# Words that show whether the next place is where the person is or wants to be.
START_WORDS = {"from", "at", "in", "inside", "outside", "near", "im", "am", "leaving", "leave", "left", "starting", "between"}
GOAL_WORDS = {"to", "towards", "toward", "reach", "reaching", "till", "until", "visit", "find", "for", "into", "locate", "then"}
VIA_WORDS = {"via", "through"}
AVOID_WORDS = {"avoid", "avoiding", "without", "except", "skip", "skipping"}
# Each asks for a different kind of route. Step-free is checked first: it matters more.
PREFER_PATTERNS = {
    "step-free": r"\b(wheelchair|step ?free|accessible|(no|without|avoid|avoiding) (stairs|steps))\b",
    "fastest": r"\b(fastest|quickest)\b",
    "shortest": r"\bshortest\b",
}
SKIP_WORDS = {"the", "a", "an", "my", "our", "your", "this", "is", "of", "campus", "right", "any", "some"}

# Everyday words. They are never treated as typos or as unknown place names.
COMMON_WORDS = set("""
i me we us you it its that these those there here he she they them who whom which what whats when wheres how why
are was were be been being do does did done dont can cant could would should will shall may might must have has had having
want need needs like please pls plz tell show give let lets know see look looking say ask help use using with without by
and or but so if then than also too very really just only now today tonight tomorrow later soon again same instead
time minute minutes metre metres meter meters place places building buildings location map one other all every each both
best good better quick quickest short fast faster slow much many more most less from on off up down over under out not no yes
algorithm algorithms search uniform cost first breadth depth gonna wanna
start starting destination end currently come coming home bro sir maam dude man guys friend friends
work works working anything something somewhere anywhere nothing else confusing confused new old student visitor
steps step explain happen happening stairs wheelchair accessible free
""".split())

# --- Look-up tables built once from the campus data -------------------------

# WHY a dict from phrase to meaning: each phrase can be checked in constant time,
# and longer phrases are tried first so "faculty hostel" beats "hostel".
PHRASES = {}
for _kind, _table in (("building", ALIASES), ("unmapped", UNMAPPED)):
    for _name, _phrases in _table.items():
        for _phrase in _phrases:
            PHRASES[_phrase] = (_kind, _name)
for _phrase, _choices in AMBIGUOUS.items():
    PHRASES[_phrase] = ("ambiguous", _choices)
LONGEST_PHRASE = max(len(p.split()) for p in PHRASES)

FACILITY_WORDS = {word: need for need, facts in FACILITIES.items() for word in facts["words"]}
INTENT_WORDS = (COMPARE_WORDS | ALTERNATIVE_WORDS | HOURS_WORDS | NEAREST_WORDS | INFO_WORDS | ROUTE_WORDS | REVERSE_WORDS)
PLACE_WORDS = {word for phrase in PHRASES for word in phrase.split()}
# Words a typo may be corrected TO (short words are too easy to confuse).
CORRECTABLE = {w for w in PLACE_WORDS | set(FACILITY_WORDS) | INTENT_WORDS if len(w) >= 4}
KNOWN_WORDS = (PLACE_WORDS | set(FACILITY_WORDS) | INTENT_WORDS | COMMON_WORDS
               | START_WORDS | GOAL_WORDS | VIA_WORDS | AVOID_WORDS | SKIP_WORDS | GREETINGS | THANKS)


@dataclass
class Place:
    kind: str             # building, ambiguous, unmapped or unknown
    value: object         # name, or a list of names when ambiguous
    role: str = None      # start, goal, via, avoid or None
    strong: bool = False  # True for "from X", False for vaguer "at X" / "near X"


@dataclass
class Understanding:
    intent: str = None
    start: Place = None
    goal: Place = None
    via: list = field(default_factory=list)  # places to pass on the way, in order
    avoid: bool = False       # "avoiding block c", which the chat cannot do
    prefer: str = None        # shortest, fastest or step-free
    algorithm: str = None
    need: str = None          # a key of FACILITIES, such as "food"
    follow_up: bool = False
    reverse: bool = False
    asks_length: bool = False  # "how far is that?"
    clock: tuple = None        # (22, 0) for "at 10pm"
    places: list = field(default_factory=list)


# --- Typos ------------------------------------------------------------------

def edit_distance(a, b):
    """Damerau-Levenshtein: fewest inserts, deletes, swaps or changes from a to b.

    WHY a table: each cell reuses the answers for shorter prefixes (dynamic
    programming), so the work is len(a) * len(b) instead of exponential.
    """
    table = [[i + j if i * j == 0 else 0 for j in range(len(b) + 1)] for i in range(len(a) + 1)]
    for i in range(1, len(a) + 1):
        for j in range(1, len(b) + 1):
            table[i][j] = min(table[i - 1][j] + 1, table[i][j - 1] + 1,
                              table[i - 1][j - 1] + (a[i - 1] != b[j - 1]))
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                table[i][j] = min(table[i][j], table[i - 2][j - 2] + 1)
    return table[-1][-1]


def fix_typo(word):
    """Return the closest known word, or the word unchanged when nothing is close.

    The first letter must match and short words allow one mistake, so ordinary
    words are not twisted into building names.
    """
    if len(word) < 4 or word in KNOWN_WORDS:
        return word
    same_letter = [known for known in CORRECTABLE if known[0] == word[0]]
    if not same_letter:
        return word
    best = min(same_letter, key=lambda known: (edit_distance(word, known), known))
    if edit_distance(word, best) > (2 if len(word) >= 8 else 1):
        return word
    if len(word) == len(best) == 4 and sorted(word) != sorted(best):
        return word  # four-letter words may only have letters swapped ("mian")
    return best


# --- Places and roles -------------------------------------------------------

def _to_words(text):
    text = text.lower().replace("->", " to ").replace("\u2192", " to ").replace("&", " and ")
    text = re.sub(r"['\u2019]", "", text)
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\bblock([a-h])\b", r"block \1", text)
    return [fix_typo(word) for word in text.split()]


def _role_before(words, index):
    """Look back past words like "the" for one that gives the place a role."""
    index -= 1
    while index >= 0 and isinstance(words[index], str) and words[index] in SKIP_WORDS:
        index -= 1
    word = words[index] if index >= 0 else None
    if isinstance(word, str):
        if word in START_WORDS:
            return "start", word == "from"
        if word in GOAL_WORDS:
            return "goal", True
        if word in VIA_WORDS:
            return "via", True
        if word in AVOID_WORDS:
            return "avoid", True
    return None, False


def _find_places(words):
    """Replace every place name in the word list with a Place object."""
    result, i = [], 0
    while i < len(words):
        for size in range(min(LONGEST_PHRASE, len(words) - i), 0, -1):
            phrase = " ".join(words[i:i + size])
            letter = re.fullmatch(r"(?:academic )?block ([a-h])", phrase)
            if phrase in PHRASES or letter:
                kind, value = PHRASES.get(phrase) or ("unmapped", f"Academic Block {letter[1].upper()}")
                result.append(Place(kind, value))
                i += size
                break
        else:
            result.append(words[i])
            i += 1
    for index, item in enumerate(result):
        if isinstance(item, Place):
            item.role, item.strong = _role_before(result, index)
    return result


def _find_unknown_places(items, anywhere):
    """Collect runs of words we do not know, such as "swimming pool".

    A run counts when a word like "to" or "from" comes just before it, or anywhere in
    the message when `anywhere` is set (the message needs a place but names none).
    """
    unknown, i = [], 0
    while i < len(items):
        j = i
        while j < len(items) and isinstance(items[j], str) and items[j] not in KNOWN_WORDS:
            j += 1
        if j > i:
            role, strong = _role_before(items, i)
            if role or anywhere:
                unknown.append(Place("unknown", " ".join(items[i:j]), role, strong))
        i = max(j, i + 1)
    return unknown


def _assign_roles(result):
    """Decide which place is the start and which is the goal. The rest are on the way."""
    result.avoid = result.avoid or any(p.role == "avoid" for p in result.places)
    result.places = [p for p in result.places if p.role != "avoid"]
    starts = [p for p in result.places if p.role == "start"]
    goals = [p for p in result.places if p.role == "goal"]
    free = [p for p in result.places if p.role is None]
    if len(starts) > 1 and not goals:
        # "food in the canteen from hostel": the clear "from" wins the start role.
        starts.sort(key=lambda p: not p.strong)
        goals = [starts.pop()]
    result.start = starts[0] if starts else None
    result.goal = goals[-1] if goals else None
    if free:
        if result.goal is None:
            if result.start is None and len(free) > 1:
                result.start = free[0]
            result.goal = free[-1]
        elif result.start is None:
            result.start = free[0]
    # WHY `is`: "hostel to library to hostel" names one building twice, as two stops.
    result.via = [p for p in result.places if p is not result.start and p is not result.goal]


# --- Intent -----------------------------------------------------------------

def _find_intent(words, text, result):
    """Rules in order of how specific they are; the first match wins."""
    def has(group):
        return any(word in group for word in words)

    result.need = next((FACILITY_WORDS[w] for w in words if w in FACILITY_WORDS), None)
    going_somewhere = bool(result.goal) and (result.goal.role == "goal" or len(result.places) > 1)

    if has(COMPARE_WORDS) or (has({"algorithm", "algorithms"}) and has({"which", "best", "better", "all", "faster"})):
        return "compare"
    if has(ALTERNATIVE_WORDS) or re.search(r"\bother (way|route|path)", text):
        return "alternative"
    if has(HOURS_WORDS) and "close to" not in text:
        return "hours"
    if has(NEAREST_WORDS) or (result.need and not result.goal):
        return "nearest"
    if HELP.search(text) and not result.places:
        return "help"
    if going_somewhere:
        return "route"
    asks_for_route = has({"route", "path", "way", "directions"})
    if result.places and has(INFO_WORDS | {"what", "whats", "have", "tell"}) and not asks_for_route:
        return "info"
    if has(ROUTE_WORDS):
        return "route"
    if not result.places and len(words) <= 6 and has(GREETINGS | THANKS):
        return "small_talk"
    return None


def understand(message, expect_place=False):
    """The one function the chatbot calls.

    `expect_place` is True when we have just asked "Where are you now?", so any
    unknown words are probably a place name.
    """
    result = Understanding()
    message = to_english(message)
    text = message.lower()
    for name, pattern in ALGORITHM_PATTERNS.items():
        if re.search(pattern, text):
            result.algorithm = result.algorithm or name
            text = re.sub(pattern, " ", text)
    words = _to_words(text)
    text = re.sub(r"\bstop(ping)?( at)?\b", "via", " ".join(words))
    result.prefer = next((name for name, p in PREFER_PATTERNS.items() if re.search(p, text)), None)
    words = text.split()
    items = _find_places(words)
    result.places = [item for item in items if isinstance(item, Place)] + _find_unknown_places(items, False)
    _assign_roles(result)
    result.intent = _find_intent(words, text, result)

    needs_place = result.intent in ("info", "hours", "nearest") or (expect_place and result.intent is None)
    asks_where = result.intent is None and ("is there" in text or any(word in INFO_WORDS for word in words))
    if not result.places and not result.need and (needs_place or asks_where):
        # A place is needed but none we know is named: is there one we do not know?
        result.places = _find_unknown_places(items, True)
        _assign_roles(result)
        if asks_where and result.places:
            result.intent = "info"
    result.follow_up = bool(FOLLOW_UP.search(text))
    result.asks_length = any(word in ("far", "long", "distance") for word in words)
    clock = re.search(r"\b(1[0-2]|[1-9])(?:[:.]([0-5]\d))?\s?(am|pm)\b", message.lower())
    if clock:
        result.clock = (int(clock[1]) % 12 + (12 if clock[3] == "pm" else 0), int(clock[2] or 0))
    result.reverse = any(word in REVERSE_WORDS for word in words) and not result.places
    return result
