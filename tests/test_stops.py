"""Tests for route1.stops. Run them with: uv run pytest"""
 
import pytest
 
from route1.stops import distance_m, find_stops_near
 
# A tiny fake list of stops, so tests don't need the real 25 MB download.
FAKE_STOPS = [
    {"stop_id": "far", "stop_name": "Far Away", "stop_lat": "40.0500", "stop_lon": "-75.1000"},
    {"stop_id": "near", "stop_name": "Right Here", "stop_lat": "39.9526", "stop_lon": "-75.1652"},
    {"stop_id": "mid", "stop_name": "A Few Blocks", "stop_lat": "39.9550", "stop_lon": "-75.1600"},
]
CITY_HALL = (39.9526, -75.1652)
 
 
def test_closest_stop_comes_first():
    results = find_stops_near(FAKE_STOPS, *CITY_HALL)
    ids = [stop["stop_id"] for stop, _ in results]
    assert ids == ["near", "mid", "far"]
 
 
def test_limit_controls_how_many_come_back():
    results = find_stops_near(FAKE_STOPS, *CITY_HALL, limit=2)
    assert len(results) == 2
 
 
def test_distance_is_about_right():
    # City Hall to 30th Street Station is roughly 1.4 km.
    meters = distance_m(39.9526, -75.1652, 39.9557, -75.1820)
    assert 1_300 < meters < 1_600
 
 
def test_bad_limit_is_rejected():
    with pytest.raises(ValueError):
        find_stops_near(FAKE_STOPS, *CITY_HALL, limit=0)

def test_limit_bigger_than_the_list():
    results = find_stops_near(FAKE_STOPS, *CITY_HALL, limit=10)
    assert len(results) == 3

def test_empty_stop_list():
    results = find_stops_near([], *CITY_HALL)
    assert results == []