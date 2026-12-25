"""Tests for the live-bus cache. The real SEPTA download is replaced with a fake."""
 
from route1 import vehicles
 
 
def reset_cache():
    vehicles._cache["fetched_at"] = None
    vehicles._cache["vehicles"] = []
 
 
def test_second_call_reuses_the_cached_answer(monkeypatch):
    reset_cache()
    calls = []
 
    def fake_download():
        calls.append(1)
        return [{"route_id": "47"}]
 
    monkeypatch.setattr(vehicles, "download_vehicles", fake_download)
    vehicles.fetch_vehicles()
    vehicles.fetch_vehicles()
    assert len(calls) == 1
 
 
def test_old_cache_is_refreshed(monkeypatch):
    reset_cache()
    calls = []
    clock = {"now": 100.0}
 
    monkeypatch.setattr(vehicles, "download_vehicles", lambda: calls.append(1) or [])
    monkeypatch.setattr(vehicles.time, "monotonic", lambda: clock["now"])
 
    vehicles.fetch_vehicles(max_age_s=15)
    clock["now"] = 120.0  # 20 seconds later, so the cache is too old
    vehicles.fetch_vehicles(max_age_s=15)
    assert len(calls) == 2
 