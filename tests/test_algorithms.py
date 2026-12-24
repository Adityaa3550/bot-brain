import itertools
import math
import random

import pytest

import algorithms as alg
import campus_data as data

PAIRS = list(itertools.permutations(data.BUILDINGS, 2))


def shortest_distances(graph):
    """Floyd-Warshall: an independent answer to check the searches against."""
    dist = {(a, b): 0 if a == b else graph[a][b]["distance"] if b in graph[a] else math.inf
            for a in graph for b in graph}
    for k, i, j in itertools.product(graph, repeat=3):
        dist[i, j] = min(dist[i, j], dist[i, k] + dist[k, j])
    return dist


TRUTH = shortest_distances(alg.GRAPH)


@pytest.mark.parametrize("start,goal", PAIRS)
def test_every_pair(start, goal):
    routes = {name: alg.find_route(start, goal, name) for name in alg.ALGORITHMS}
    for name, route in routes.items():
        assert route["path"][0] == start and route["path"][-1] == goal
        assert all(b in alg.GRAPH[a] for a, b in zip(route["path"], route["path"][1:]))
        assert route["distance"] >= TRUTH[start, goal]
        assert route["nodes_explored"] == len(route["steps"])
    assert routes["UCS"]["distance"] == routes["A*"]["distance"] == TRUTH[start, goal]


@pytest.mark.parametrize("name", alg.ALGORITHMS)
def test_same_start_and_goal(name):
    route = alg.find_route("Library", "Library", name)
    assert route["path"] == ["Library"] and route["distance"] == 0


def test_heuristic_never_overestimates():
    scale = alg.heuristic_scale(alg.GRAPH)
    for a, b in PAIRS:
        assert scale * alg.straight_line(a, b) <= TRUTH[a, b] + 1e-9


@pytest.mark.parametrize("name", alg.ALGORITHMS)
def test_one_way_path_is_respected(name):
    graph = data.build_graph([("Main Gate", "Admin Block", 320, {"one_way": True}),
                              ("Admin Block", "Library", 50)])
    assert alg.find_route("Main Gate", "Library", name, graph)["distance"] == 370
    assert alg.find_route("Library", "Main Gate", name, graph) is None


@pytest.mark.parametrize("name", alg.ALGORITHMS)
def test_unreachable(name):
    graph = data.build_graph([("Main Gate", "Admin Block", 320)])
    assert alg.find_route("Main Gate", "Canteen", name, graph) is None


def test_walking_speed_changes_time_not_distance():
    graph = data.build_graph([("Main Gate", "Admin Block", 120, {"speed": 1.0})])
    route = alg.find_route("Main Gate", "Admin Block", "UCS", graph)
    assert route["distance"] == 120 and route["walking_time"] == 2.0


def test_random_graphs_with_one_way_paths():
    """A* must equal UCS and the independent answer on graphs we did not design."""
    rng = random.Random(7)
    names = list(data.BUILDINGS)
    for _ in range(60):
        paths = [(a, b, rng.randint(5, 900), {"one_way": rng.random() < 0.4})
                 for a, b in itertools.combinations(names, 2) if rng.random() < 0.3]
        graph = data.build_graph(paths)
        truth = shortest_distances(graph)
        for a, b in PAIRS:
            for name in ("UCS", "A*"):
                route = alg.find_route(a, b, name, graph)
                assert (route["distance"] if route else math.inf) == truth[a, b]


def _all_simple_paths(graph, path, goal):
    if path[-1] == goal:
        yield path
        return
    for n in graph[path[-1]]:
        if n not in path:
            yield from _all_simple_paths(graph, path + [n], goal)


def test_alternatives_are_the_true_next_best_routes():
    """Checked against a list of every possible route, on our map and on random ones."""
    rng = random.Random(3)
    names = list(data.BUILDINGS)[:7]
    graphs = [alg.GRAPH] + [data.build_graph(
        [(a, b, rng.randint(5, 900), {"one_way": rng.random() < 0.3})
         for a, b in itertools.combinations(names, 2) if rng.random() < 0.6]) for _ in range(15)]
    for graph in graphs:
        for a, b in itertools.permutations(names, 2):
            lengths = sorted(alg.describe_path(p, graph)["distance"] for p in _all_simple_paths(graph, [a], b))
            others = alg.alternative_routes(a, b, 2, graph)
            assert [route["distance"] for route in others] == lengths[1:3]
            assert all(len(set(route["path"])) == len(route["path"]) for route in others)


def test_fastest_route_avoids_a_slow_path():
    graph = data.build_graph([("Main Gate", "Admin Block", 100, {"speed": 0.2}),
                              ("Main Gate", "Library", 90), ("Library", "Admin Block", 90)])
    for name in ("UCS", "A*"):
        assert alg.find_route("Main Gate", "Admin Block", name, graph)["distance"] == 100
        assert alg.find_route("Main Gate", "Admin Block", name, graph, "time")["distance"] == 180


def test_random_fastest_routes():
    rng = random.Random(11)
    names = list(data.BUILDINGS)
    for _ in range(40):
        graph = data.build_graph([(a, b, rng.randint(5, 900), {"speed": rng.choice((0.5, 1.4, 3.0))})
                                  for a, b in itertools.combinations(names, 2) if rng.random() < 0.3])
        for a, b in PAIRS:
            times = [route["walking_time"] if route else None
                     for route in (alg.find_route(a, b, name, graph, "time") for name in ("UCS", "A*"))]
            assert times[0] == times[1]


def test_steps_show_queue_values():
    last = alg.find_route("Main Gate", "Canteen", "A*")["steps"][-1]
    assert last["current"] == "Canteen" and last["h"] == 0 and last["f"] == last["g"] == 810



def test_one_way_on_every_real_path():
    """Make each campus path one-way in turn, both ways round. All pairs must still agree."""
    for i, (a, b, metres, *_) in enumerate(data.PATHS):
        for path in ((a, b, metres, {"one_way": True}), (b, a, metres, {"one_way": True})):
            graph = data.build_graph(data.PATHS[:i] + [path] + data.PATHS[i + 1:])
            truth = shortest_distances(graph)
            for start, goal in PAIRS:
                for name in alg.ALGORITHMS:
                    route = alg.find_route(start, goal, name, graph)
                    if route is None:
                        assert truth[start, goal] == math.inf
                        continue
                    assert (path[1], path[0]) not in zip(route["path"], route["path"][1:])
                    if name in ("UCS", "A*"):
                        assert route["distance"] == truth[start, goal]


def test_bfs_uses_the_fewest_paths():
    for start, goal in PAIRS:
        fewest = min(len(path) for path in _all_simple_paths(alg.GRAPH, [start], goal))
        assert len(alg.find_route(start, goal, "BFS")["path"]) == fewest


@pytest.mark.parametrize("name", alg.ALGORITHMS)
def test_unreachable_search_looks_everywhere_before_giving_up(name):
    graph = data.build_graph([("Main Gate", "Admin Block", 320), ("Admin Block", "Library", 10)])
    result = alg.ALGORITHMS[name]("Main Gate", "Canteen", graph)
    assert result["path"] is None and result["nodes_explored"] == 3
    assert result["steps"][-1]["frontier"] == []


@pytest.mark.parametrize("name", alg.ALGORITHMS)
def test_each_step_visits_one_new_place(name):
    for start, goal in PAIRS:
        steps = alg.find_route(start, goal, name)["steps"]
        for i, step in enumerate(steps):
            assert len(set(step["visited"])) == i + 1 and step["visited"][-1] == step["current"]
            if name != "DFS":  # a stack may still hold a place that was reached another way
                assert not {item["node"] for item in step["frontier"]} & set(step["visited"])


@pytest.mark.parametrize("name,visited,path,distance", [
    # BFS goes level by level: both neighbours of the start come before anything further away.
    ("BFS", ["Main Gate", "Library", "Canteen", "Admin Block", "Main Hostel"], ["Main Gate", "Canteen", "Main Hostel"], 900),
    # DFS follows the first branch to its end before it looks at the second one.
    ("DFS", ["Main Gate", "Library", "Admin Block", "Auditorium", "Main Hostel"],
     ["Main Gate", "Library", "Admin Block", "Auditorium", "Main Hostel"], 400),
    # UCS always takes the shortest total so far: 0, 100, 200, 300, 400 metres.
    ("UCS", ["Main Gate", "Library", "Admin Block", "Auditorium", "Main Hostel"],
     ["Main Gate", "Library", "Admin Block", "Auditorium", "Main Hostel"], 400),
])
def test_visiting_order_worked_out_by_hand(name, visited, path, distance):
    """Our campus is too simple to show a queue and a stack behaving differently, so use this map."""
    graph = data.build_graph([
        ("Main Gate", "Library", 100), ("Main Gate", "Canteen", 450), ("Library", "Admin Block", 100),
        ("Admin Block", "Auditorium", 100), ("Auditorium", "Main Hostel", 100), ("Canteen", "Main Hostel", 450)])
    route = alg.find_route("Main Gate", "Main Hostel", name, graph)
    assert route["steps"][-1]["visited"] == visited
    assert route["path"] == path and route["distance"] == distance
