"""Campus facts: buildings, paths, names people use. No logic about searching or chat.

RULE: nothing here may be invented. Anything unknown is marked TODO and must come
from aditya or a campus survey. Every other module reads its facts from this file.
"""
import math
import re
from datetime import datetime, timedelta, timezone

# Normal walking speed in metres per second, used where a path sets no speed.
WALKING_SPEED = 1.4

# TODO(aditya): Academic Block A and Student Center are in the assignment and slides
#   but have no coordinates or connections here, so they are listed as UNMAPPED.
# TODO(aditya): confirm hours. The old reports disagree: Admin Block closes 5 or 6 PM,
#   Canteen closes 9 or 10 PM, Hostel is 24/7 or 5 AM - 10 PM.
# TODO(aditya): confirm Blocks B and D are still under construction.
BUILDINGS = {
    "Main Gate": {"coordinates": (13.221371, 77.755112), "type": "Entry", "hours": "24/7", "services": "Security, Campus Map"},
    "Admin Block": {"coordinates": (13.222201, 77.755277), "type": "Admin", "hours": "9 AM - 5 PM", "services": "Admissions, Finance, Offices"},
    "Library": {"coordinates": (13.221823, 77.755435), "type": "Academic", "hours": "8 AM - 10 PM", "services": "Books, Study Rooms, Computers"},
    "Auditorium": {"coordinates": (13.222017, 77.755388), "type": "Academic", "hours": "Event Based", "services": "Events, Seminars, Workshops"},
    "Academic Block B": {"coordinates": (13.223147, 77.754911), "type": "Academic", "hours": "Under Construction", "services": "Future Classrooms"},
    "Academic Block C": {"coordinates": (13.223345, 77.755969), "type": "Academic", "hours": "8 AM - 6 PM", "services": "Classrooms, Labs, Faculty Cabins"},
    "Academic Block D": {"coordinates": (13.222556, 77.756232), "type": "Academic", "hours": "Under Construction", "services": "Future Classrooms"},
    "Canteen": {"coordinates": (13.224877, 77.757148), "type": "Service", "hours": "7 AM - 9 PM", "services": "Food Court, Beverages, Snacks"},
    "Medical Center": {"coordinates": (13.224494, 77.757009), "type": "Service", "hours": "24/7", "services": "First Aid, Doctor on Call, Pharmacy"},
    "Main Hostel": {"coordinates": (13.224525, 77.758944), "type": "Residential", "hours": "24/7", "services": "Accommodation, Common Room"},
    "Sports Ground": {"coordinates": (13.228847, 77.757402), "type": "Sports", "hours": "6 AM - 8 PM", "services": "Cricket Pitch, Running Track, Pavilion"},
}

# The order matters to BFS and DFS: neighbours are tried in the order listed here.
# (from, to, metres). Optional 4th item, with any of these:
#   {"one_way": True, "speed": metres_per_second, "step_free": True or False}
# TODO(aditya): the six paths marked CHECK are shorter than the GPS straight line
#   between their ends, which is impossible. Distance or coordinates are wrong.
# TODO(aditya): no one-way paths or special walking speeds have been supplied.
# TODO(aditya): mark every path "step_free" True or False. Until at least one is marked,
#   the app refuses to give step-free routes, because a wrong one could strand someone.
PATHS = [
    ("Main Gate", "Admin Block", 320),
    ("Admin Block", "Library", 10),            # CHECK
    ("Admin Block", "Auditorium", 10),         # CHECK
    ("Admin Block", "Academic Block B", 300),
    ("Admin Block", "Academic Block C", 370),
    ("Admin Block", "Academic Block D", 400),
    ("Academic Block C", "Canteen", 120),      # CHECK
    ("Canteen", "Medical Center", 10),         # CHECK
    ("Canteen", "Main Hostel", 170),           # CHECK
    ("Academic Block C", "Main Hostel", 200),  # CHECK
    ("Canteen", "Sports Ground", 510),
]

# The three source-destination pairs used for the algorithm comparison.
COMPARISON_PAIRS = [
    ("Main Hostel", "Library"),
    ("Main Gate", "Sports Ground"),
    ("Medical Center", "Main Hostel"),
]

# What people call each building. Everything is lower case with no punctuation.
ALIASES = {
    "Main Gate": ["main gate", "maingate", "gate", "entrance", "campus entrance", "entry gate"],
    "Admin Block": ["admin block", "admin", "admin building", "administration", "administration block", "admin office", "office"],
    "Library": ["library", "lib"],
    "Auditorium": ["auditorium", "audi", "seminar hall"],
    "Academic Block B": ["academic block b", "block b", "b block"],
    "Academic Block C": ["academic block c", "block c", "c block"],
    "Academic Block D": ["academic block d", "block d", "d block"],
    "Canteen": ["canteen", "mess", "food court", "foodcourt", "cafeteria"],
    "Medical Center": ["medical center", "medical centre", "medical", "clinic", "health center", "health centre", "hospital"],
    "Main Hostel": ["main hostel", "hostel", "dorm", "dormitory"],
    "Sports Ground": ["sports ground", "sports complex", "sports arena", "sports", "playground", "cricket ground", "cricket pitch", "running track"],
}

# Real or likely places we hold no map data for. Naming them lets the chatbot say
# "not on my map" instead of guessing a similar name (Block A must not become Block B).
UNMAPPED = {
    "Academic Block A": ["academic block a", "block a", "a block"],
    "Student Center": ["student center", "student centre"],
    "Laundry": ["laundry", "laundry shop"],
    "Faculty Hostel": ["faculty hostel"],
    "Cafe": ["cafe"],
    "Football Ground": ["football ground"],
    "Basketball Court": ["basketball court"],
    "Volleyball Court": ["volleyball court"],
    "Tennis Court": ["tennis court"],
}

# Words that could mean several buildings, so the chatbot must ask which one.
AMBIGUOUS = {
    "academic block": ["Academic Block B", "Academic Block C", "Academic Block D"],
    "academic building": ["Academic Block B", "Academic Block C", "Academic Block D"],
    "block": ["Academic Block B", "Academic Block C", "Academic Block D", "Admin Block"],
}

# Needs -> buildings that meet them, taken from the services listed above. Two buildings
# under the same need can stand in for each other when one is closed.
# TODO(aditya): most needs have one building, so there is often no open alternative.
FACILITIES = {
    "food": {"buildings": ["Canteen"], "words": ["food", "eat", "eating", "hungry", "lunch", "dinner", "breakfast", "snack", "snacks", "coffee", "tea", "drink", "meal", "starving", "bite", "thirsty"]},
    "medical help": {"buildings": ["Medical Center"], "words": ["doctor", "sick", "ill", "unwell", "hurt", "injured", "medicine", "medicines", "pharmacy", "fever", "headache", "emergency"]},
    "a place to study": {"buildings": ["Library"], "words": ["study", "studying", "books", "book", "computers", "computer"]},
    "sports": {"buildings": ["Sports Ground"], "words": ["cricket", "running", "exercise", "play"]},
    "admissions and fees": {"buildings": ["Admin Block"], "words": ["admission", "admissions", "fees", "fee", "finance"]},
    "classrooms and labs": {"buildings": ["Academic Block C", "Academic Block B", "Academic Block D"], "words": ["classroom", "classrooms", "class", "classes", "lab", "labs", "faculty"]},
}

# India has one time zone and no daylight saving, so a fixed offset is enough.
CAMPUS_TIME = timezone(timedelta(hours=5, minutes=30))


def build_graph(paths=PATHS):
    """Return {place: {neighbour: {"distance", "speed", "time", "step_free"}}}.

    WHY a dict of dicts: looking up a place's neighbours, or one path's length, takes
    constant time. A table of every pair (a matrix) would hold 121 cells for 11 places,
    although only 22 of them are paths. A one-way path is simply stored in one direction only, so every
    algorithm respects it without any special code.
    """
    graph = {name: {} for name in BUILDINGS}
    for start, end, distance, *extra in paths:
        options = extra[0] if extra else {}
        speed = options.get("speed", WALKING_SPEED)
        edge = {"distance": distance, "speed": speed, "time": distance / speed,  # time in seconds
                "step_free": options.get("step_free")}  # None means nobody has checked
        graph[start][end] = edge
        if not options.get("one_way"):
            graph[end][start] = edge
    return graph


def _to_minutes(hour, minute, half):
    return (int(hour) % 12 + (12 if half == "PM" else 0)) * 60 + int(minute or 0)


def opening_times(building):
    """(opens, closes) in minutes after midnight, or None when no clock times are listed."""
    match = re.fullmatch(r"(\d+)(?::(\d+))? (AM|PM) - (\d+)(?::(\d+))? (AM|PM)", BUILDINGS[building]["hours"])
    if not match:
        return None
    parts = match.groups()
    return _to_minutes(*parts[:3]), _to_minutes(*parts[3:])


def is_open(building, now=None):
    """True or False from the listed hours, or None when they give no clock times."""
    hours = BUILDINGS[building]["hours"]
    if hours == "24/7":
        return True
    if hours == "Under Construction":
        return False
    times = opening_times(building)
    if not times:
        return None
    opens, closes = times
    now = now or datetime.now(CAMPUS_TIME)
    minute = now.hour * 60 + now.minute
    if opens <= closes:
        return opens <= minute < closes
    return minute >= opens or minute < closes  # open past midnight


def position_in_metres(place):
    """Turn latitude/longitude into flat x, y metres.

    A degree of longitude is shorter than a degree of latitude away from the equator,
    so it is scaled by cos(latitude). Over one campus the Earth is flat enough for this.
    """
    latitude, longitude = BUILDINGS[place]["coordinates"]
    metres_per_degree = math.pi * 6371000 / 180
    return (longitude * metres_per_degree * math.cos(math.radians(13.2246)),
            latitude * metres_per_degree)
