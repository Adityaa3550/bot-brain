"""Plans a trip: several stops, closed paths, route type, closed buildings, nearest place.

The algorithms only ever see a graph. Everything a person can choose is turned into a
smaller graph or a different cost first, so BFS, DFS, UCS and A* need no special cases.
"""
from dataclasses import dataclass

import algorithms
from campus_data import BUILDINGS, FACILITIES, PATHS, WALKING_SPEED, is_open, opening_times

MAX_STOPS = 6
PREFERENCES = ("shortest", "fastest", "step-free")


class PlanError(Exception):
    """A trip that cannot be planned. `key` names the sentence in messages.py."""

    def __init__(self, key, status=400, **values):
        super().__init__(key)
        self.key, self.status, self.values = key, status, values
        self.context = None  # the chatbot stores the conversation here


@dataclass(frozen=True)
class Settings:
    algorithm: str = "A*"
    prefer: str = "shortest"
    # WHY frozensets: a closed path is closed both ways, and {A, B} equals {B, A}.
    blocked: frozenset = frozenset()

    @property
    def cost(self):
        return "time" if self.prefer == "fastest" else "distance"

    def graph(self):
        """The campus without closed paths, and without steps when that was asked for."""
        if self.prefer == "step-free" and not step_data_known():
            raise PlanError("no_step_data")
        return {a: {b: edge for b, edge in edges.items()
                    if frozenset((a, b)) not in self.blocked
                    and (self.prefer != "step-free" or edge["step_free"])}
                for a, edges in algorithms.GRAPH.items()}


def step_data_known():
    return any(edge["step_free"] is not None for edges in algorithms.GRAPH.values() for edge in edges.values())


def speed_data_known():
    return any(edge["speed"] != WALKING_SPEED for edges in algorithms.GRAPH.values() for edge in edges.values())


def read_blocked(items):
    """Turn ["Main Gate|Admin Block"] into closed paths. Anything not on the map is ignored."""
    real = {frozenset(path[:2]) for path in PATHS}
    items = items if isinstance(items, (list, tuple)) else []
    return frozenset(frozenset(item.split("|")) for item in items if isinstance(item, str)) & real


def plan_trip(stops, settings=Settings()):
    """Walk through all stops in the order given. Raises PlanError when it is impossible."""
    stops = [stop for i, stop in enumerate(stops) if i == 0 or stop != stops[i - 1]]
    if len(stops) < 2:
        raise PlanError("same_place")
    if len(stops) > MAX_STOPS:
        raise PlanError("too_many_stops", most=MAX_STOPS)
    graph = settings.graph()
    parts = []
    for start, goal in zip(stops, stops[1:]):
        route = algorithms.find_route(start, goal, settings.algorithm, graph, settings.cost)
        if route is None:
            raise PlanError("no_path_closed" if settings.blocked else "no_path", 404, start=start, goal=goal)
        parts.append(route)

    path = parts[0]["path"] + [place for part in parts[1:] for place in part["path"][1:]]
    trip = {**algorithms.describe_path(path, graph), "stops": stops, "algorithm": settings.algorithm,
            "prefer": settings.prefer, "unit": "s" if settings.cost == "time" else "m",
            "nodes_explored": sum(part["nodes_explored"] for part in parts), "parts": parts,
            "alternatives": [], "notices": [notice for start, goal in zip(stops, stops[1:])
                                            if (notice := closed_notice(start, goal, settings))]}
    if len(parts) == 1:
        trip["steps"] = parts[0]["steps"]
        # BFS and DFS may already have taken one of the other ways, so leave that one out.
        # Then the best route itself belongs in the list.
        best = algorithms.find_route(*stops, "UCS", graph, settings.cost)
        ways = [algorithms.describe_path(best["path"], graph),
                *algorithms.alternative_routes(*stops, 2, graph, settings.cost)]
        trip["alternatives"] = [way for way in ways if way["path"] != path][:2]
    return trip


def compare(stops, settings=Settings()):
    """All four algorithms on the same trip, without the long step lists."""
    rows = []
    for name in algorithms.ALGORITHMS:
        trip = plan_trip(stops, Settings(name, settings.prefer, settings.blocked))
        rows.append({key: trip[key] for key in
                     ("algorithm", "path", "distance", "walking_time", "nodes_explored")})
    return {"stops": stops, "start": stops[0], "goal": stops[-1], "prefer": settings.prefer, "results": rows}


def usable(building):
    """Buildings under construction are never worth walking to."""
    return BUILDINGS[building]["hours"] != "Under Construction"


def _nearest_of(start, buildings, settings):
    """The cheapest route from start to any of the buildings, or None."""
    graph = settings.graph()
    routes = [algorithms.find_route(start, building, "UCS", graph, settings.cost) for building in buildings]
    return min((route for route in routes if route),
               key=lambda route: route["walking_time" if settings.cost == "time" else "distance"], default=None)


def nearest(start, need, settings=Settings()):
    """Name of the nearest place for a need: an open one first, otherwise a closed one."""
    buildings = [name for name in FACILITIES[need]["buildings"] if usable(name)]
    for group in ([b for b in buildings if is_open(b) is not False], buildings):
        route = _nearest_of(start, group, settings)
        if route:
            return route["path"][-1]
    raise PlanError("no_path_need", 404, start=start, need=need)


def need_of(building):
    return next((need for need, facts in FACILITIES.items() if building in facts["buildings"]), None)


def closed_notice(start, building, settings=Settings(), now=None):
    """None when the building is open. Otherwise when it opens and the nearest open stand-in.

    A stand-in must offer the same thing: a closed canteen is never swapped for a library.
    """
    if is_open(building, now) is not False:
        return None
    need = need_of(building)
    others = [name for name in (FACILITIES[need]["buildings"] if need else [])
              if name != building and is_open(name, now)]
    if start in others:
        instead = {"name": start, "distance": 0}
    else:
        route = _nearest_of(start, others, settings)
        instead = {"name": route["path"][-1], "distance": route["distance"]} if route else None
    return {"place": building, "need": need, "alternative": instead,
            "opens": BUILDINGS[building]["hours"].split(" - ")[0] if opening_times(building) else None}
