"""BFS, DFS, UCS and A*, written by hand.

Every search returns the same dictionary:
  path            list of places, or None when the goal cannot be reached
  nodes_explored  how many places were taken OUT of the frontier and visited
  steps           one snapshot per visited place, for the step-by-step view

Counting visited places (not places merely added to the frontier) in all four
algorithms is what makes the comparison fair.

UCS and A* can minimise either cost stored on a path: "distance" (metres, for the
shortest route) or "time" (seconds, for the fastest). BFS and DFS ignore both.
"""
import heapq
import math
from collections import deque

from campus_data import build_graph, position_in_metres

GRAPH = build_graph()


def straight_line(a, b):
    """Euclidean distance in metres between two places."""
    (x1, y1), (x2, y2) = position_in_metres(a), position_in_metres(b)
    return math.hypot(x2 - x1, y2 - y1)


def heuristic_scale(graph, cost="distance"):
    """The factor that stops the A* heuristic from ever overestimating.

    A* is only guaranteed optimal if h never exceeds the true remaining distance.
    Normally the straight line is always shorter than the path. Some supplied path
    lengths are shorter than the straight line, so we find the worst ratio
    path / straight line and shrink the heuristic by it. Then for every path
    h(a) - h(b) <= length(a, b), which also makes h consistent.
    With realistic distances this returns 1, the plain Euclidean heuristic.
    For the fastest route the same ratio is seconds per metre of straight line.
    """
    ratios = [edge[cost] / straight_line(a, b)
              for a in graph for b, edge in graph[a].items() if straight_line(a, b) > 0]
    return min([1.0] + ratios)


def _rebuild_path(came_from, goal):
    """Walk the parent links back from the goal, then reverse them.

    WHY a dict of parents: each place remembers only the place before it. That is much
    smaller than keeping a whole path for every place waiting in the frontier.
    """
    if goal not in came_from:
        return None
    path = []
    place = goal
    while place is not None:
        path.append(place)
        place = came_from[place]
    return path[::-1]


def bfs(start, goal, graph=GRAPH, cost=None):
    """Breadth-first: fewest stops, not always fewest metres.

    WHY a queue (deque): first in, first out means places are visited level by level.
    A deque removes from the front in O(1); a list's pop(0) has to shift every item.
    """
    queue = deque([start])
    came_from = {start: None}  # also serves as the "already seen" set
    visited, steps = [], []
    found = False
    while queue:
        current = queue.popleft()
        visited.append(current)
        found = current == goal
        if not found:
            for neighbour in graph[current]:
                if neighbour not in came_from:
                    came_from[neighbour] = current
                    queue.append(neighbour)
        steps.append({"current": current, "visited": list(visited),
                      "frontier": [{"node": n} for n in queue]})
        if found:
            break
    return {"path": _rebuild_path(came_from, goal) if found else None,
            "nodes_explored": len(visited), "steps": steps}


def dfs(start, goal, graph=GRAPH, cost=None):
    """Depth-first: follows one branch to its end first, so the path may be long.

    WHY a stack (list): last in, first out means the newest place is tried next.
    append() and pop() at the end of a list are both O(1).
    """
    stack = [start]
    came_from = {start: None}
    # WHY both: the list keeps the order for the step-by-step view, and the set answers
    # "visited already?" in O(1), where the list would be searched from the beginning.
    visited, visited_set, steps = [], set(), []
    found = False
    while stack:
        current = stack.pop()
        if current in visited_set:
            continue  # it was pushed twice, by two different neighbours
        visited.append(current)
        visited_set.add(current)
        found = current == goal
        if not found:
            # Reversed so the first listed neighbour ends up on top of the stack.
            for neighbour in reversed(list(graph[current])):
                if neighbour not in visited_set:
                    came_from[neighbour] = current
                    stack.append(neighbour)
        steps.append({"current": current, "visited": list(visited),
                      "frontier": [{"node": n} for n in stack]})
        if found:
            break
    return {"path": _rebuild_path(came_from, goal) if found else None,
            "nodes_explored": len(visited), "steps": steps}


def _best_first(start, goal, graph, cost, heuristic):
    """Shared loop of UCS and A*. They differ only in the heuristic h.

    WHY a priority queue (heapq): we always need the place with the lowest f = g + h.
    A heap gives it in O(log n); searching a plain list would take O(n) every time.
    g is the cost so far (metres or seconds), h the estimated cost still to go.
    """
    frontier = [(heuristic(start), 0, start)]  # (f, g, place)
    # WHY a dict of best costs: a heap cannot change an entry that is already inside. So a
    # cheaper way to a place is pushed as a new entry, and this tells us which one counts.
    best_g = {start: 0}
    came_from = {start: None}
    visited, visited_set, steps = [], set(), []
    found = False
    while frontier:
        f, g, current = heapq.heappop(frontier)
        if current in visited_set:
            continue  # an older, longer entry for a place we already finished
        visited.append(current)
        visited_set.add(current)
        # Stop when the goal is REMOVED, not when first seen: a shorter way to it
        # could still be waiting in the queue.
        found = current == goal
        if not found:
            for neighbour, edge in graph[current].items():
                new_g = g + edge[cost]
                if new_g < best_g.get(neighbour, math.inf):
                    best_g[neighbour] = new_g
                    came_from[neighbour] = current
                    heapq.heappush(frontier, (new_g + heuristic(neighbour), new_g, neighbour))
        steps.append({
            "current": current, "g": round(g, 1), "h": round(f - g, 1), "f": round(f, 1),
            "visited": list(visited),
            "frontier": [{"node": n, "g": round(ng, 1), "h": round(nf - ng, 1), "f": round(nf, 1)}
                         for nf, ng, n in sorted(frontier) if n not in visited_set and ng == best_g[n]],
        })
        if found:
            break
    return {"path": _rebuild_path(came_from, goal) if found else None,
            "nodes_explored": len(visited), "steps": steps}


def ucs(start, goal, graph=GRAPH, cost="distance"):
    """Uniform cost: always extends the cheapest route so far. Always optimal."""
    return _best_first(start, goal, graph, cost, lambda place: 0)


def a_star(start, goal, graph=GRAPH, cost="distance"):
    """UCS plus a Euclidean estimate that pulls the search towards the goal."""
    scale = heuristic_scale(graph, cost)
    return _best_first(start, goal, graph, cost, lambda place: scale * straight_line(place, goal))


ALGORITHMS = {"BFS": bfs, "DFS": dfs, "UCS": ucs, "A*": a_star}


def describe_path(path, graph=GRAPH):
    """Total distance, walking time and the separate legs of a path."""
    legs = [(a, b, graph[a][b]) for a, b in zip(path, path[1:])]
    seconds = sum(edge["time"] for _, _, edge in legs)
    return {
        "path": path,
        "distance": sum(edge["distance"] for _, _, edge in legs),
        "walking_time": round(seconds / 60, 2),
        "segments": [{"from": a, "to": b, "distance": edge["distance"]} for a, b, edge in legs],
    }


def find_route(start, goal, algorithm="A*", graph=GRAPH, cost="distance"):
    """Run one algorithm. Returns None when no path exists."""
    result = ALGORITHMS[algorithm](start, goal, graph, cost)
    if result["path"] is None:
        return None
    return {**describe_path(result["path"], graph), "algorithm": algorithm,
            "nodes_explored": result["nodes_explored"], "steps": result["steps"]}


def alternative_routes(start, goal, count=2, graph=GRAPH, cost="distance"):
    """Up to `count` more routes after the best one, cheapest first (Yen's algorithm).

    Every other route follows a known one for a while and then turns off somewhere. So
    for each place on the last route found we keep the part up to that place, close the
    turnings already used there, and let UCS finish the trip. The cheapest unused
    answer is the next best route.

    WHY candidates stay in a list: it never holds more than a handful of routes, and we
    must check for duplicates in it, which a heap cannot do any faster.
    """
    best = ucs(start, goal, graph, cost)["path"]
    if best is None:
        return []

    def total(path):
        return sum(graph[a][b][cost] for a, b in zip(path, path[1:]))

    found, candidates = [best], []
    while len(found) <= count:
        last = found[-1]
        for i in range(len(last) - 1):
            kept = last[:i + 1]
            used_turnings = {path[i + 1] for path in found if path[:i + 1] == kept}
            passed = set(kept[:-1])  # never walk through the same place twice
            smaller = {a: {b: edge for b, edge in edges.items()
                           if b not in passed and not (a == kept[-1] and b in used_turnings)}
                       for a, edges in graph.items() if a not in passed}
            rest = ucs(kept[-1], goal, smaller, cost)["path"]
            if rest and kept[:-1] + rest not in candidates:
                candidates.append(kept[:-1] + rest)
        if not candidates:
            break  # the map has no more ways
        found.append(min(candidates, key=total))
        candidates.remove(found[-1])
    return [describe_path(path, graph) for path in found[1:]]
