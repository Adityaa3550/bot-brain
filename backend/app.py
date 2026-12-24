"""The web API. It checks requests and passes them to the trip planner and chatbot."""
import mimetypes
import os
from urllib.parse import urlencode

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from flask_cors import CORS

import algorithms
import planner
import qr
from campus_data import BUILDINGS, COMPARISON_PAIRS, FACILITIES, PATHS, opening_times
from chatbot import chat
from messages import LANGUAGES, language, say
from planner import PlanError

load_dotenv()
# Some Windows computers list .js as plain text, and browsers refuse to run that.
mimetypes.add_type("text/javascript", ".js")

FRONTEND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "frontend")
app = Flask(__name__, static_folder=FRONTEND, static_url_path="/")
CORS(app)

MAX_MESSAGE_LENGTH = 500
NAMES = {name.lower(): name for name in BUILDINGS}


@app.before_request
def choose_language():
    wanted = request.args.get("lang", "en")
    language.set(wanted if wanted in LANGUAGES else "en")


@app.errorhandler(PlanError)
def plan_error(problem):
    """Every trip that cannot be planned becomes one readable sentence."""
    return jsonify({"error": say(problem.key, **problem.values), "code": problem.key}), problem.status


def place_from_url(value):
    """Capital letters do not matter. None when the place is not on the map."""
    return NAMES.get((value or "").strip().lower())


def read_stops():
    """start, then every `via` in order, then goal."""
    args = request.args
    stops = [place_from_url(name) for name in (args.get("start"), *args.getlist("via"), args.get("goal"))]
    if None in stops:
        raise PlanError("choose_places")
    return stops


def make_settings(algorithm, prefer, blocked):
    if algorithm not in algorithms.ALGORITHMS:
        raise PlanError("unknown_algorithm")
    if prefer not in planner.PREFERENCES:
        raise PlanError("unknown_preference")
    return planner.Settings(algorithm, prefer, planner.read_blocked(blocked))


def read_settings():
    args = request.args
    return make_settings(args.get("algo", "A*").upper(), args.get("prefer", "shortest"), args.getlist("blocked"))


@app.get("/")
def index():
    return app.send_static_file("index.html")


@app.get("/locations")
def get_locations():
    """Everything the page needs to draw the map and the building cards."""
    return jsonify({
        "nodes": list(BUILDINGS),
        "coordinates": {name: facts["coordinates"] for name, facts in BUILDINGS.items()},
        "building_info": {name: {**{key: facts[key] for key in ("type", "hours", "services")},
                                 "times": opening_times(name)}
                          for name, facts in BUILDINGS.items()},
        "paths": [{"from": a, "to": b, "distance": d, "one_way": bool(extra and extra[0].get("one_way"))}
                  for a, b, d, *extra in PATHS],
        "needs": [need for need, facts in FACILITIES.items()
                  if any(planner.usable(name) for name in facts["buildings"])],
        "has_speeds": planner.speed_data_known(),
        "has_steps": planner.step_data_known(),
    })


@app.get("/find_path")
def find_path():
    return jsonify(planner.plan_trip(read_stops(), read_settings()))


@app.get("/compare")
def compare():
    """One trip when start and goal are given, otherwise the three standard pairs."""
    settings = read_settings()
    if "start" not in request.args and "goal" not in request.args:
        return jsonify([planner.compare(list(pair), settings) for pair in COMPARISON_PAIRS])
    return jsonify([planner.compare(read_stops(), settings)])


@app.get("/nearest")
def nearest():
    """The route to the nearest place for a need, such as /nearest?start=Library&need=food"""
    start, need = place_from_url(request.args.get("start")), request.args.get("need")
    if not start:
        raise PlanError("choose_places")
    if need not in FACILITIES:
        raise PlanError("choose_need")
    settings = read_settings()
    return jsonify(planner.plan_trip([start, planner.nearest(start, need, settings)], settings))


@app.get("/qr")
def qr_code():
    """A QR code for a building. Scanning it opens the app with that building as the start."""
    place = place_from_url(request.args.get("place"))
    if not place:
        raise PlanError("choose_places")
    # Set PUBLIC_URL when the app has a real address, because phones cannot open "localhost".
    base = os.environ.get("PUBLIC_URL") or request.host_url
    link = f"{base.rstrip('/')}/?{urlencode({'at': place})}"
    try:
        return jsonify({"place": place, "link": link, "svg": qr.svg(link)})
    except ValueError as problem:
        return jsonify({"error": str(problem)}), 400


@app.post("/chatbot")
def chatbot():
    data = request.get_json(silent=True)
    data = data if isinstance(data, dict) else {}
    message = data.get("message")
    if not isinstance(message, str) or not message.strip():
        raise PlanError("empty_message")
    if len(message) > MAX_MESSAGE_LENGTH:
        raise PlanError("long_message", most=MAX_MESSAGE_LENGTH)
    prefer = data.get("prefer") if data.get("prefer") in planner.PREFERENCES else "shortest"
    settings = make_settings("A*", prefer, data.get("blocked"))
    return jsonify(chat(message.strip(), data.get("context"), settings, language.get()))


if __name__ == "__main__":
    # Debug mode lets visitors run code on the server, so it is off unless asked for.
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=5000)
