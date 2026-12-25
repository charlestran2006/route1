"""Tests for the API. The real stops file and the live feed are replaced with fakes."""
 
from fastapi.testclient import TestClient
 
from route1 import api
 
FAKE_STOPS = [
    {"stop_id": "near", "stop_name": "Right Here", "stop_lat": "39.9526", "stop_lon": "-75.1652"},
    {"stop_id": "far", "stop_name": "Far Away", "stop_lat": "40.0500", "stop_lon": "-75.1000"},
]
FAKE_VEHICLES = [
    {"route_id": "47", "vehicle_id": "8123", "lat": 39.938, "lon": -75.154, "timestamp": 1766338000}
]
 
 
def make_client(monkeypatch):
    monkeypatch.setattr(api, "download_gtfs", lambda: None)
    monkeypatch.setattr(api, "load_bus_stops", lambda: FAKE_STOPS)
    monkeypatch.setattr(api, "fetch_vehicles", lambda: FAKE_VEHICLES)
    return TestClient(api.app)
 
 
def test_stops_near_returns_closest_first(monkeypatch):
    with make_client(monkeypatch) as client:
        response = client.get("/stops/near", params={"lat": 39.9526, "lon": -75.1652})
    assert response.status_code == 200
    names = [stop["name"] for stop in response.json()]
    assert names == ["Right Here", "Far Away"]
 
 
def test_stops_near_respects_limit(monkeypatch):
    with make_client(monkeypatch) as client:
        response = client.get("/stops/near", params={"lat": 39.9526, "lon": -75.1652, "limit": 1})
    assert len(response.json()) == 1
 
 
def test_stops_near_rejects_bad_latitude(monkeypatch):
    with make_client(monkeypatch) as client:
        response = client.get("/stops/near", params={"lat": 999, "lon": -75.1652})
    assert response.status_code == 422
 
 
def test_vehicles_returns_the_feed(monkeypatch):
    with make_client(monkeypatch) as client:
        response = client.get("/vehicles")
    assert response.status_code == 200
    assert response.json()[0]["route_id"] == "47"
 
 
def test_vehicles_returns_502_when_septa_is_down(monkeypatch):
    def broken():
        raise OSError("no network")
 
    with make_client(monkeypatch) as client:
        monkeypatch.setattr(api, "fetch_vehicles", broken)
        response = client.get("/vehicles")
    assert response.status_code == 502
 