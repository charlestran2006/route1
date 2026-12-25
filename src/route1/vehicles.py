"""Fetch live SEPTA bus positions."""

import time
import urllib.request

import truststore
from google.transit import gtfs_realtime_pb2

truststore.inject_into_ssl()

VEHICLES_URL = "https://www3.septa.org/gtfsrt/septa-pa-us/Vehicle/rtVehiclePosition.pb"


# Remember the last answer so many requests share one trip to SEPTA.
_cache: dict = {"fetched_at": None, "vehicles": []}


def fetch_vehicles(max_age_s: float = 15.0) -> list[dict]:
    """Return every bus reporting right now, reusing an answer younger than `max_age_s`."""
    now = time.monotonic()
    fetched_at = _cache["fetched_at"]
    if fetched_at is not None and now - fetched_at < max_age_s:
        return _cache["vehicles"]

    vehicles = download_vehicles()
    _cache["fetched_at"] = now
    _cache["vehicles"] = vehicles
    return vehicles


def download_vehicles() -> list[dict]:
    """Ask SEPTA for every bus that is reporting right now (no caching)."""
    data = urllib.request.urlopen(VEHICLES_URL, timeout=20).read()
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(data)

    vehicles = []
    for entity in feed.entity:
        if not entity.HasField("vehicle"):
            continue
        v = entity.vehicle
        vehicles.append(
            {
                "route_id": v.trip.route_id,
                "vehicle_id": v.vehicle.id,
                "lat": v.position.latitude,
                "lon": v.position.longitude,
                "timestamp": v.timestamp,
            }
        )
    return vehicles
