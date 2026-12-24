"""Trips with several stops, closed paths, route types, closed buildings and nearest places."""
import itertools
from datetime import datetime

import pytest

import algorithms
import campus_data as data
import planner
from app import app
from planner import PlanError, Settings, plan_trip

NIGHT, NOON = datetime(2026, 1, 1, 23), datetime(2026, 1, 1, 12)
C_TO_CANTEEN = planner.read_blocked(["Academic Block C|Canteen"])


@pytest.fixture
def campus(monkeypatch):
    """Swap in a made-up map for one test."""
    return lambda paths: monkeypatch.setattr(algorithms, "GRAPH", data.build_graph(paths))


def test_trip_is_the_sum_of_its_parts():
    for stops in itertools.permutations(["Main Hostel", "Library", "Canteen", "Main Gate"], 3):
        trip = plan_trip(list(stops))
        parts = [algorithms.find_route(a, b) for a, b in zip(stops, stops[1:])]
        assert trip["distance"] == sum(part["distance"] for part in parts)
        assert trip["distance"] == sum(leg["distance"] for leg in trip["segments"])
        assert trip["path"][0] == stops[0] and trip["path"][-1] == stops[-1]


def test_trip_limits():
    assert plan_trip(["Library", "Library", "Canteen"])["stops"] == ["Library", "Canteen"]
    for stops, key in ((["Library", "Library"], "same_place"), (["Library", "Canteen"] * 4, "too_many_stops")):
        with pytest.raises(PlanError) as problem:
            plan_trip(stops)
        assert problem.value.key == key


@pytest.mark.parametrize("name", algorithms.ALGORITHMS)
def test_closed_path_is_never_used(name):
    open_trip = plan_trip(["Library", "Canteen"], Settings(name))
    trip = plan_trip(["Library", "Canteen"], Settings(name, blocked=C_TO_CANTEEN))
    assert trip["path"] == ["Library", "Admin Block", "Academic Block C", "Main Hostel", "Canteen"]
    assert trip["distance"] == 750 >= open_trip["distance"]
    assert plan_trip(["Canteen", "Library"], Settings(name, blocked=C_TO_CANTEEN))["distance"] == 750


def test_closed_path_can_cut_a_place_off():
    with pytest.raises(PlanError) as problem:
        plan_trip(["Main Gate", "Library"], Settings(blocked=planner.read_blocked(["Admin Block|Main Gate"])))
    assert problem.value.key == "no_path_closed"


def test_only_real_paths_can_be_closed():
    assert planner.read_blocked(["Library|Canteen", "x", 5, None]) == frozenset()
    assert planner.read_blocked("Main Gate|Admin Block") == frozenset()


def test_alternatives_never_repeat_the_route_shown():
    for name in algorithms.ALGORITHMS:
        for a, b in itertools.permutations(data.BUILDINGS, 2):
            trip = plan_trip([a, b], Settings(name))
            paths = [trip["path"]] + [way["path"] for way in trip["alternatives"]]
            assert len({tuple(path) for path in paths}) == len(paths)


def test_step_free_is_refused_until_the_data_exists():
    with pytest.raises(PlanError) as problem:
        plan_trip(["Library", "Canteen"], Settings(prefer="step-free"))
    assert problem.value.key == "no_step_data"


def test_step_free_uses_only_paths_known_to_be_free(campus):
    campus([("Main Gate", "Library", 100, {"step_free": False}), ("Main Gate", "Admin Block", 200, {"step_free": True}),
            ("Admin Block", "Library", 200, {"step_free": True}), ("Library", "Canteen", 50)])
    free = Settings(prefer="step-free")
    assert plan_trip(["Main Gate", "Library"], free)["distance"] == 400
    with pytest.raises(PlanError):  # nobody has checked the last path, so it is not promised
        plan_trip(["Main Gate", "Canteen"], free)


def test_closed_building_gets_an_open_stand_in():
    notice = planner.closed_notice("Main Gate", "Academic Block B", now=NOON)
    assert notice["alternative"] == {"name": "Academic Block C", "distance": 690} and notice["opens"] is None
    # At night Block C is closed too, so nothing is suggested.
    assert planner.closed_notice("Main Gate", "Academic Block B", now=NIGHT)["alternative"] is None
    canteen = planner.closed_notice("Main Gate", "Canteen", now=NIGHT)
    assert canteen["opens"] == "7 AM" and canteen["alternative"] is None
    assert planner.closed_notice("Main Gate", "Canteen", now=NOON) is None
    assert planner.closed_notice("Main Gate", "Auditorium", now=NIGHT) is None  # hours unknown


def test_nearest_skips_buildings_under_construction():
    assert planner.nearest("Admin Block", "classrooms and labs") == "Academic Block C"


def test_api_with_every_option():
    client = app.test_client()
    get = lambda url: client.get(url)
    trip = get("/find_path?start=Main+Hostel&via=Library&goal=Canteen&blocked=Academic+Block+C|Canteen").get_json()
    assert trip["stops"] == ["Main Hostel", "Library", "Canteen"] and trip["distance"] == 580 + 750
    assert get("/find_path?start=Library&via=Hogwarts&goal=Canteen").status_code == 400
    assert get("/find_path?start=Library&goal=Canteen&prefer=magic").status_code == 400
    assert get("/find_path?start=Main+Gate&goal=Library&blocked=Main+Gate|Admin+Block").status_code == 404
    assert get("/nearest?start=Library&need=food").get_json()["path"][-1] == "Canteen"
    assert get("/nearest?start=Library&need=gold").status_code == 400
    table = get("/compare?start=Main+Hostel&via=Library&goal=Canteen").get_json()[0]
    assert table["results"][-1]["distance"] == 1080
    assert "सूची" in get("/find_path?lang=hi").get_json()["error"]


def test_qr_code_holds_the_right_link(monkeypatch):
    client = app.test_client()
    monkeypatch.setenv("PUBLIC_URL", "https://campus.example/")
    for name in data.BUILDINGS:
        code = client.get("/qr", query_string={"place": name}).get_json()
        assert code["link"].startswith("https://campus.example/?at=") and code["svg"].startswith("<svg")
        assert client.get(code["link"].replace("https://campus.example", "")).status_code == 200
    assert client.get("/qr?place=x").status_code == 400
