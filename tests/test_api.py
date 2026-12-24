"""The web API, used the way the page uses it."""
import itertools

import pytest

import algorithms
import campus_data as data
from app import app

PAIRS = list(itertools.permutations(data.BUILDINGS, 2))


@pytest.fixture
def client():
    return app.test_client()


def test_every_pair_with_every_algorithm(client):
    """What the page receives must be a real, complete route on our own paths."""
    for start, goal in PAIRS:
        for name in algorithms.ALGORITHMS:
            answer = client.get("/find_path", query_string={"start": start, "goal": goal, "algo": name})
            trip = answer.get_json()
            assert answer.status_code == 200 and trip["algorithm"] == name
            assert (trip["path"][0], trip["path"][-1]) == (start, goal)
            assert trip["distance"] == sum(algorithms.GRAPH[a][b]["distance"] for a, b in zip(trip["path"], trip["path"][1:]))
            assert trip["steps"][0]["current"] == start and trip["steps"][-1]["current"] == goal


def test_same_start_and_goal_is_explained(client):
    for name in data.BUILDINGS:
        answer = client.get("/find_path", query_string={"start": name, "goal": name})
        assert answer.status_code == 400 and answer.get_json()["code"] == "same_place"


def test_unreachable_place_is_explained(client):
    query = {"start": "Library", "goal": "Main Gate", "blocked": "Main Gate|Admin Block"}
    for name in algorithms.ALGORITHMS:
        answer = client.get("/find_path", query_string={**query, "algo": name})
        assert answer.status_code == 404 and "Main Gate" in answer.get_json()["error"]


def test_one_way_path_reaches_the_page_and_the_route(client, monkeypatch):
    paths = [("Main Gate", "Admin Block", 320, {"one_way": True}), ("Admin Block", "Library", 10)]
    monkeypatch.setattr(algorithms, "GRAPH", data.build_graph(paths))
    monkeypatch.setattr("app.PATHS", paths)
    assert [path["one_way"] for path in client.get("/locations").get_json()["paths"]] == [True, False]
    assert client.get("/find_path?start=Main Gate&goal=Library").get_json()["distance"] == 330
    assert client.get("/find_path?start=Library&goal=Main Gate").status_code == 404


def test_locations_match_the_campus_data(client):
    page = client.get("/locations").get_json()
    assert page["nodes"] == list(data.BUILDINGS) and len(page["paths"]) == len(data.PATHS)
    assert page["building_info"]["Canteen"]["times"] == [7 * 60, 21 * 60]


def test_strange_values_never_crash_the_server(client):
    for url in ("/find_path", "/find_path?start=&goal=", "/compare?start=Library", "/nearest", "/qr", "/find_path?lang=xx",
                "/find_path?start=<script>&goal=Library"):
        answer = client.get(url)
        assert answer.status_code == 400 and answer.get_json()["error"], url
