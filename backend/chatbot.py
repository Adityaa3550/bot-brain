"""The chatbot: message -> intent + places -> check -> run our algorithm -> reply.

Every number and fact in a reply comes from algorithms.py or campus_data.py, and every
sentence from messages.py.

The server stores nothing between messages. Each reply carries a small `context`
(last start, goal, algorithm...), the browser sends it back with the next message,
and it is checked again here. WHY: any server process can answer any message, and
two people chatting at once can never mix up their conversations.
"""
from dataclasses import replace
from datetime import datetime

import algorithms
import planner
from campus_data import BUILDINGS, CAMPUS_TIME, COMPARISON_PAIRS, FACILITIES, UNMAPPED, is_open
from languages import detect
from llm import understand_with_llm
from messages import language, say
from planner import PlanError, Settings
from understand import Place, understand

ROUTE_INTENTS = {"route", "alternative", "compare", "nearest"}
PLACE_INTENTS = {"info", "hours"}
COMMON_PLACES = ["Main Gate", "Main Hostel", "Library", "Canteen", "Academic Block C"]


# --- Small helpers ----------------------------------------------------------

def option(label, message=None):
    """A clickable button. Pressing it sends `message` as if the person typed it.

    Messages are always English, so buttons work the same in every language.
    """
    return {"label": label, "message": message or label}


def clean_context(context):
    """Keep only context values we recognise, because it comes from the browser."""
    context = context if isinstance(context, dict) else {}
    clean = {}
    for key, allowed in (("start", BUILDINGS), ("goal", BUILDINGS), ("algorithm", algorithms.ALGORITHMS),
                         ("need", FACILITIES), ("intent", ROUTE_INTENTS | PLACE_INTENTS),
                         ("prefer", planner.PREFERENCES), ("missing", ("start", "goal"))):
        value = context.get(key)
        clean[key] = value if isinstance(value, str) and value in allowed else None
    via = context.get("via")
    via = via if isinstance(via, list) else []
    clean["via"] = [name for name in via if isinstance(name, str) and name in BUILDINGS][:planner.MAX_STOPS]
    return clean


def minutes(route):
    return max(1, round(route["walking_time"]))


def hours_text(building, clock=None):
    """Listed hours, and whether that means open now or at a time the person named."""
    hours = BUILDINGS[building]["hours"]
    fixed = {"24/7": "always_open", "Under Construction": "construction", "Event Based": "events_only"}
    if hours in fixed:
        return say(fixed[hours])
    moment = datetime.now(CAMPUS_TIME)
    if clock:
        moment = moment.replace(hour=clock[0], minute=clock[1])
    state = "open" if is_open(building, moment) else "closed"
    return say(f"{state}_{'at' if clock else 'now'}", hours=hours, time=moment.strftime("%I:%M %p").lstrip("0"))


def building_text(building):
    return say("building", name=building, services=BUILDINGS[building]["services"], hours=hours_text(building))


def closed_text(notice):
    """The closed building, when it opens, and the nearest open stand-in if there is one."""
    first = (say("is_closed", place=notice["place"], opens=notice["opens"]) if notice["opens"]
             else say("is_construction", place=notice["place"]))
    other = notice["alternative"]
    if other:
        return f"{first} {say('go_instead' if other['distance'] else 'already_instead', **other)}"
    return f"{first} {say('none_instead', need=notice['need'])}" if notice["need"] else first


def title(stops):
    return say("title", start=stops[0], goal=stops[1]) if len(stops) == 2 else " > ".join(stops)


def stops_of(ctx):
    return [ctx["start"], *ctx["via"], ctx["goal"]]


def answer(reply, intent, status="ok", options=(), context=None, **extra):
    context = context or {}
    return {"reply": reply, "intent": intent, "status": status, "options": list(options),
            "context": context, "start": context.get("start"), "goal": context.get("goal"),
            "algorithm": context.get("algorithm"), "missing": context.get("missing"), **extra}


# --- Replies, one function per intent ---------------------------------------

def reply_same_place(ctx):
    goal = ctx["goal"]
    return answer(say("already_here", name=goal, about=building_text(goal)), ctx["intent"], "same_place",
                  [option(say("b_elsewhere"), "I need directions")], ctx)


def reply_route(ctx, settings, intro=""):
    if ctx["start"] == ctx["goal"] and not ctx["via"]:
        return reply_same_place(ctx)
    ctx = {**ctx, "algorithm": settings.algorithm}
    trip = planner.plan_trip(stops_of(ctx), settings)
    steps = "\n".join(f"{i}. {say('step', place=leg['to'], distance=leg['distance'])}"
                      for i, leg in enumerate(trip["segments"], 1))
    lines = [intro + say("route", title=title(trip["stops"]), distance=trip["distance"], minutes=minutes(trip),
                         algorithm=settings.algorithm, explored=trip["nodes_explored"]), steps, "",
             building_text(ctx["goal"])]
    lines += [closed_text(notice) for notice in trip["notices"]]
    if settings.prefer == "fastest" and not planner.speed_data_known():
        lines.append(say("same_speed"))

    other = "BFS" if settings.algorithm != "BFS" else "A*"
    options = [option(say("b_go_instead", name=notice["alternative"]["name"]), f"take me to {notice['alternative']['name']}")
               for notice in trip["notices"][-1:] if notice["alternative"] and notice["alternative"]["distance"]]
    if len(trip["stops"]) == 2:
        options.append(option(say("b_other"), "is there another way?"))
    options += [option(say("b_compare"), "Compare algorithms"),
                option(say("b_with", algorithm=other), f"Show it with {other}"),
                option(say("b_back"), "and the way back?")]
    return answer("\n".join(lines), ctx["intent"], options=options, context=ctx, route=trip)


def reply_alternative(ctx, settings):
    start, goal = ctx["start"], ctx["goal"]
    ctx = {**ctx, "via": []}
    if start == goal:
        return reply_same_place(ctx)
    trip = planner.plan_trip([start, goal], replace(settings, algorithm="UCS"))
    again = f"route from {start} to {goal}"
    if not trip["alternatives"]:
        return answer(say("one_route", start=start, goal=goal, distance=trip["distance"], minutes=minutes(trip)),
                      "alternative", "no_alternative", [option(say("b_show"), again)], ctx, route=trip)
    lines = [say("other_routes", start=start, goal=goal)]
    lines += [say("way", distance=way["distance"], minutes=minutes(way), path=" > ".join(way["path"]))
              for way in trip["alternatives"]]
    best = "best_route" if settings.prefer == "shortest" else f"best_route_{settings.prefer}"
    lines += ["", say(best, distance=trip["distance"], path=" > ".join(trip["path"]))]
    # `selected` tells the page which of the routes to draw: 1 is the first other way.
    return answer("\n".join(lines), "alternative", options=[option(say("b_shortest"), again)],
                  context=ctx, route=trip, selected=1)


def reply_compare(ctx, settings):
    trips = [stops_of(ctx)] if ctx["start"] and ctx["goal"] else [list(pair) for pair in COMPARISON_PAIRS]
    if len(trips[0]) == 2 and trips[0][0] == trips[0][1]:
        return reply_same_place(ctx)
    tables = [planner.compare(stops, settings) for stops in trips]
    blocks = []
    for table in tables:
        lines = [say("compare_row", algorithm=row["algorithm"], distance=row["distance"], explored=row["nodes_explored"])
                 for row in table["results"]]
        blocks.append("\n".join([title(table["stops"]), *lines]))
    blocks.append(say("compare_end_fastest" if settings.prefer == "fastest" else "compare_end"))
    options = ([option(say("b_with", algorithm=name), f"Show it with {name}") for name in algorithms.ALGORITHMS]
               if len(trips) == 1 else [])
    return answer("\n\n".join(blocks), "compare", options=options, context=ctx, comparison=tables)


def reply_nearest(ctx, settings):
    goal = planner.nearest(ctx["start"], ctx["need"], settings)
    return reply_route({**ctx, "goal": goal, "via": []}, settings,
                       intro=say("nearest", need=ctx["need"], name=goal) + "\n")


def reply_info(ctx):
    building = ctx["goal"]
    return answer(building_text(building), "info", context=ctx, place=building,
                  options=[option(say("b_go"), f"take me to {building}")])


def reply_hours(ctx, clock=None):
    building = ctx["goal"]
    return answer(say("hours", name=building, hours=hours_text(building, clock)), "hours", context=ctx, place=building,
                  options=[option(say("b_go"), f"take me to {building}"),
                           option(say("b_about", name=building), f"tell me about {building}")])


def starters():
    return [option(say("b_example"), "route from hostel to library"), option(say("b_food"), "I need food"),
            option(say("b_hours"), "Library hours"), option(say("b_compare"), "compare all the algorithms")]


def reply_small_talk(ctx, message):
    text = message.lower()
    if any(word in text for word in ("thank", "thx", "\u0927\u0928\u094d\u092f", "\u0936\u0941\u0915\u094d\u0930\u093f\u092f\u093e", "\u0ca7\u0ca8\u0ccd\u0caf")):
        key = "welcome"
    else:
        key = "goodbye" if "bye" in text else "hello"
    return answer(say(key), "small_talk", context=ctx, options=starters())


# --- Asking for what is missing ---------------------------------------------

def ask(ctx, missing, choices=None, intro="", status="needs_input"):
    """Ask ONE short question, with buttons."""
    ctx = {**ctx, "missing": missing}
    if choices:
        question = "ask_which"
    elif ctx["intent"] in PLACE_INTENTS:
        question = "ask_building"
    else:
        question = f"ask_{missing}"
    names = [name for name in choices or COMMON_PLACES if name not in (ctx["start"], ctx["goal"])]
    return answer(f"{intro}{say(question)}", ctx["intent"], status, [option(name) for name in names], ctx)


def shown_name(place):
    if place.kind == "ambiguous":
        return " / ".join(place.value)
    known = place.value in BUILDINGS or place.value in UNMAPPED or place.value.startswith("Academic Block")
    return place.value if known else f'"{place.value}"'


def problem_with(place, ctx, role):
    """If a named place cannot be used, return the reply that says so."""
    if place is None or place.kind == "building":
        return None
    if place.kind == "ambiguous":
        return ask(ctx, role, choices=place.value)
    return ask(ctx, role, intro=say("not_on_map", name=shown_name(place)) + " ", status="unknown_place")


# --- The pipeline -----------------------------------------------------------

def usable(place):
    return place.value if place and place.kind == "building" else None


def merge_context(result, old):
    """Fill gaps from the conversation so follow-ups like "with BFS" make sense."""
    had_pair = bool(old["start"] and old["goal"])
    start, goal = usable(result.start), usable(result.goal)
    ctx = {"intent": result.intent, "start": start, "goal": goal, "algorithm": result.algorithm,
           "need": result.need, "missing": None, "prefer": result.prefer,
           "via": [name for place in result.via if (name := usable(place))] if result.intent in (None, "route", "compare") else []}

    # 1. The person is answering our question.
    if old["missing"] and len(result.places) == 1 and result.intent in (None, "route", "info"):
        place = result.places[0]
        slot = place.role if place.role and old["intent"] not in PLACE_INTENTS else old["missing"]
        result.start, result.goal = (place, None) if slot == "start" else (None, place)
        return {**old, "missing": None, "algorithm": result.algorithm or old["algorithm"], slot: usable(place)}

    # 2. "and the way back?"
    if result.reverse and had_pair:
        return {**old, "intent": "route", "missing": None, "start": old["goal"], "goal": old["start"],
                "via": old["via"][::-1]}

    # 3. Follow-ups that name no place: "show it with BFS", "another way?", "when does it close".
    if not result.places and had_pair and not result.need:
        if (result.intent in ("compare", "alternative") or result.asks_length
                or ((result.algorithm or result.prefer) and result.intent in (None, "route"))):
            return {**ctx, "intent": result.intent or "route", "start": old["start"], "goal": old["goal"],
                    "via": old["via"], "prefer": result.prefer or old["prefer"]}
    if not result.places and result.intent in PLACE_INTENTS and old["goal"]:
        return {**ctx, "start": old["start"], "goal": old["goal"]}

    # 4. "what about ...?" repeats the last request with one thing changed.
    if result.follow_up and old["intent"] and result.places and result.intent in (None, "route", "info"):
        ctx.update(intent=old["intent"], algorithm=result.algorithm or old["algorithm"], need=old["need"],
                   prefer=result.prefer or old["prefer"])
        if old["intent"] in ROUTE_INTENTS:
            if ctx["intent"] == "nearest" and goal:
                ctx["intent"] = "route"
            ctx["start"] = start or (old["start"] if not result.start else None)
            ctx["goal"] = goal or (old["goal"] if not result.goal else None)
            if ctx["goal"] == old["goal"]:
                ctx["via"] = ctx["via"] or old["via"]  # only the start changed
        return ctx

    # 5. "from the main gate" after a route: keep the destination.
    if result.intent in (None, "route") and result.start and result.start.strong and not result.goal and old["goal"]:
        ctx.update(intent="route", goal=old["goal"], via=ctx["via"] or old["via"])
    return ctx


def ask_llm(message, result):
    """Let the optional LLM fill in the meaning. Its values are already checked."""
    guess = understand_with_llm(message)
    if guess:
        result.intent, result.algorithm = guess["intent"], guess["algorithm"]
        result.start = Place("building", guess["start"], "start") if guess["start"] else None
        result.goal = Place("building", guess["goal"], "goal") if guess["goal"] else None
        result.places = [place for place in (result.start, result.goal) if place]


def chat(message, context=None, settings=Settings(), lang="en"):
    """Answer one message. `settings` holds the route type and closed paths set on the page."""
    language.set(detect(message) or lang)  # Hindi or Kannada letters win over the page language
    old = clean_context(context)
    result = understand(message, expect_place=bool(old["missing"]))
    if result.intent is None and not (result.places or result.algorithm or result.reverse or result.prefer):
        ask_llm(message, result)
    try:
        return _reply(message, result, old, settings)
    except PlanError as problem:
        options = [option(say("b_show"), "show the shortest route")] if problem.key == "no_step_data" else []
        return answer(say(problem.key, **problem.values), "route", problem.key, options, problem.context)


def _reply(message, result, old, settings):
    if result.intent == "help":
        return answer(say("help"), "help", context=old, options=starters())
    if result.intent == "small_talk":
        return reply_small_talk(old, message)

    ctx = merge_context(result, old)
    if ctx["intent"] is None:
        if not result.places:
            return answer(say("not_understood"), "unknown", "unknown", starters(), old)
        # A place on its own: "library" asks about it, "I'm at the library" is a start.
        ctx["intent"] = "route" if result.start else "info"

    if ctx["intent"] in PLACE_INTENTS:
        problem = problem_with(result.goal or result.start, ctx, "goal")
        if problem:
            return problem
        ctx["goal"] = ctx["goal"] or ctx["start"]
        if not ctx["goal"]:
            return ask(ctx, "goal")
        return reply_info(ctx) if ctx["intent"] == "info" else reply_hours(ctx, result.clock)

    # What the message says wins over what is set on the page.
    settings = replace(settings, algorithm=ctx["algorithm"] or "A*", prefer=ctx["prefer"] or settings.prefer)
    try:
        return _reply_route_intent(result, ctx, settings)
    except PlanError as problem:
        problem.context = ctx  # so "swap them" or "with BFS" still works after a failure
        raise


def _reply_route_intent(result, ctx, settings):
    if ctx["intent"] == "compare" and not (result.places or ctx["start"] or ctx["goal"]):
        return reply_compare(ctx, settings)

    for role, place in (("goal", result.goal), ("start", result.start)):
        problem = problem_with(place, ctx, role)
        if problem:
            return problem

    if ctx["intent"] == "nearest":
        if ctx["goal"]:  # "nearest medical center": the building itself tells us the need
            ctx["need"] = planner.need_of(ctx["goal"])
        elif ctx["need"] and not ctx["start"]:
            about = " ".join(building_text(name) for name in FACILITIES[ctx["need"]]["buildings"] if planner.usable(name))
            return ask(ctx, "start", intro=f"{about}\n")
        if ctx["need"] and ctx["start"]:
            return reply_nearest(ctx, settings)

    if not ctx["goal"]:
        return ask(ctx, "goal")
    if not ctx["start"]:
        return ask(ctx, "start")
    if ctx["intent"] == "alternative":
        return reply_alternative(ctx, settings)
    if ctx["intent"] == "compare":
        return reply_compare(ctx, settings)
    # Say what was left out instead of quietly dropping it.
    intro = "".join(say("left_out", name=shown_name(place)) + "\n" for place in result.via if place.kind != "building")
    if result.avoid:
        intro += say("cannot_avoid") + "\n"
    return reply_route(ctx, settings, intro)
