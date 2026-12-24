"""The campus facts must fit together, because every other file trusts them."""
from datetime import datetime

import pytest

import algorithms
import campus_data as data


def test_paths_join_known_buildings_once():
    pairs = [frozenset(path[:2]) for path in data.PATHS]
    assert len(set(pairs)) == len(pairs)  # no path is listed twice
    for start, end, distance, *_ in data.PATHS:
        assert start in data.BUILDINGS and end in data.BUILDINGS and start != end
        assert distance > 0


def test_every_building_is_complete_and_has_a_nickname():
    assert set(data.ALIASES) == set(data.BUILDINGS)
    for name, facts in data.BUILDINGS.items():
        assert all(facts[key] for key in ("coordinates", "type", "hours", "services")), name


def test_no_nickname_means_two_places():
    names = [alias for table in (data.ALIASES, data.UNMAPPED) for aliases in table.values() for alias in aliases]
    names += data.AMBIGUOUS
    assert len(set(names)) == len(names)


def test_needs_and_sample_trips_use_known_buildings():
    used = [name for facts in data.FACILITIES.values() for name in facts["buildings"]]
    used += [name for pair in data.COMPARISON_PAIRS for name in pair]
    assert set(used) <= set(data.BUILDINGS)
    assert len(data.COMPARISON_PAIRS) == 3


def test_graph_has_both_directions_of_a_normal_path():
    for start, end, distance, *_ in data.PATHS:
        assert algorithms.GRAPH[start][end]["distance"] == distance == algorithms.GRAPH[end][start]["distance"]


@pytest.mark.parametrize("hours,hour,expected", [
    ("8 AM - 10 PM", 7, False), ("8 AM - 10 PM", 8, True), ("8 AM - 10 PM", 21, True), ("8 AM - 10 PM", 22, False),
    ("6 PM - 2 AM", 23, True), ("6 PM - 2 AM", 1, True), ("6 PM - 2 AM", 12, False),  # open past midnight
    ("12 AM - 12 PM", 0, True), ("12 AM - 12 PM", 12, False),
    ("24/7", 3, True), ("Under Construction", 12, False), ("Event Based", 12, None),
])
def test_opening_hours(monkeypatch, hours, hour, expected):
    monkeypatch.setitem(data.BUILDINGS["Library"], "hours", hours)
    assert data.is_open("Library", datetime(2026, 1, 1, hour)) is expected
