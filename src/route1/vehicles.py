"""Fetch live SEPTA bus positions."""

import urllib.request

import truststore
from google.transit import gtfs_realtime_pb2

truststore.inject_into_ssl()

VEHICLES_URL = "https://www3.septa.org/gtfsrt/septa-pa-us/Vehicle/rtVehiclePosition.pb"


def fetch_vehicles() -> list[dict]:
    """Return every bus that is reporting right now, as simple dictionaries."""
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
