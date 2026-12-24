"""The 50-query chatbot test set, written before the chatbot itself.

Each case is (turns, expected). `turns` is a list of messages sent in order, so
follow-up questions can be tested. Only the LAST reply is checked.

Expected keys: intent, status, start, goal, algorithm, missing, says (a list of
phrases that must all appear in the reply). A key that is left out is not checked.
"""


def route(start, goal, **more):
    return dict(intent="route", status="ok", start=start, goal=goal, **more)


HOSTEL_TO_LIBRARY = "Find path from Hostel to Library"

QUERIES = [
    # --- Routes, formal and casual ---
    ([HOSTEL_TO_LIBRARY], route("Main Hostel", "Library", says=["580 m"])),
    (["how do i get to the canteen from main gate"], route("Main Gate", "Canteen", says=["810 m"])),
    (["Navigate from Main Gate to Admin Block"], route("Main Gate", "Admin Block", says=["320 m"])),
    (["show route from academic block c to sports ground using BFS"],
     route("Academic Block C", "Sports Ground", algorithm="BFS")),
    (["hostel -> medical center"], route("Main Hostel", "Medical Center", says=["180 m"])),
    (["how far is the canteen from the library?"], route("Library", "Canteen", says=["500 m"])),
    (["how long does it take to walk between the main gate and block c"],
     route("Main Gate", "Academic Block C")),
    (["i'm in the library and want to go to the sports ground"], route("Library", "Sports Ground")),
    (["admin block to auditorium with a*"], route("Admin Block", "Auditorium", algorithm="A*")),
    (["take me from the auditorium to block d using uniform cost search"],
     route("Auditorium", "Academic Block D", algorithm="UCS")),
    # --- Aliases ---
    (["route from the mess to the lib"], route("Canteen", "Library")),
    (["way from entrance to food court"], route("Main Gate", "Canteen")),
    (["c block to b block"], route("Academic Block C", "Academic Block B", says=["670 m"])),
    (["hostel to cricket ground dfs"], route("Main Hostel", "Sports Ground", algorithm="DFS")),
    # --- Typos ---
    (["find paht from hostle to libary"], route("Main Hostel", "Library")),
    (["mian gate to cantene"], route("Main Gate", "Canteen")),
    (["directons from auditorum to medcial center"], route("Auditorium", "Medical Center")),
    (["libary timngs"], dict(intent="hours", status="ok", goal="Library", says=["8 AM - 10 PM"])),
    # --- Comparison ---
    (["compare algorithms from main gate to canteen"],
     dict(intent="compare", status="ok", start="Main Gate", goal="Canteen", says=["BFS", "DFS", "UCS", "A*"])),
    (["compare all the algorithms"], dict(intent="compare", status="ok", says=["Main Hostel", "BFS"])),
    (["which algorithm is best between hostel and library"],
     dict(intent="compare", status="ok", start="Main Hostel", goal="Library")),
    # --- Building info and hours ---
    (["tell me about Academic Block B"], dict(intent="info", status="ok", goal="Academic Block B", says=["Under Construction"])),
    (["what services does the admin block have"], dict(intent="info", status="ok", goal="Admin Block", says=["Admissions"])),
    (["where is the mess"], dict(intent="info", status="ok", goal="Canteen")),
    (["What are the library hours?"], dict(intent="hours", status="ok", goal="Library", says=["8 AM - 10 PM"])),
    (["is the lib open now"], dict(intent="hours", status="ok", goal="Library", says=["8 AM - 10 PM"])),
    (["when does the food court close"], dict(intent="hours", status="ok", goal="Canteen", says=["9 PM"])),
    (["is block d open"], dict(intent="hours", status="ok", goal="Academic Block D", says=["Under Construction"])),
    # --- Nearest facility and casual needs ---
    (["I'm at the hostel, need food"], dict(intent="nearest", status="ok", start="Main Hostel", goal="Canteen", says=["170 m"])),
    (["nearest medical center from the library"], dict(intent="nearest", status="ok", start="Library", goal="Medical Center")),
    (["i feel sick, i am at block c"], dict(intent="nearest", status="ok", start="Academic Block C", goal="Medical Center")),
    (["im hungry"], dict(intent="nearest", status="needs_input", missing="start", says=["Canteen"])),
    # --- Alternative routes ---
    (["alternative route from hostel to admin block"],
     dict(intent="alternative", status="ok", start="Main Hostel", goal="Admin Block", says=["570 m", "660 m"])),
    (["another way from main gate to library"],
     dict(intent="alternative", status="no_alternative", start="Main Gate", goal="Library")),
    # --- Context ---
    ([HOSTEL_TO_LIBRARY, "what about from the main gate?"], route("Main Gate", "Library", says=["330 m"])),
    ([HOSTEL_TO_LIBRARY, "show it with BFS"], route("Main Hostel", "Library", algorithm="BFS")),
    ([HOSTEL_TO_LIBRARY, "is there another way?"], dict(intent="alternative", status="ok", start="Main Hostel", goal="Library")),
    ([HOSTEL_TO_LIBRARY, "when does it close"], dict(intent="hours", status="ok", goal="Library", says=["10 PM"])),
    ([HOSTEL_TO_LIBRARY, "and the way back?"], route("Library", "Main Hostel")),
    # --- Something missing: one question, then the answer ---
    (["take me to the library"], dict(intent="route", status="needs_input", missing="start", goal="Library")),
    (["take me to the library", "hostel"], route("Main Hostel", "Library")),
    (["i need directions"], dict(intent="route", status="needs_input", missing="goal")),
    (["how do i get to the academic block from the gate"], dict(status="needs_input", missing="goal", start="Main Gate")),
    # --- Unknown places and same start/end ---
    (["take me to the swimming pool"], dict(status="unknown_place", says=["swimming pool"])),
    (["where is block A"], dict(status="unknown_place", says=["Academic Block A"])),
    (["route from hogwarts to library"], dict(status="unknown_place", goal="Library", says=["hogwarts"])),
    (["route from library to library"], dict(intent="route", status="same_place", says=["already"])),
    # --- Help and small talk ---
    (["what can you do"], dict(intent="help", status="ok")),
    (["hello"], dict(intent="small_talk", status="ok")),
    (["this place is confusing"], dict(intent="unknown")),
]
assert len(QUERIES) == 50
