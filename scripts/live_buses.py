"""Print where SEPTA buses are right now (step 5)."""
 
import urllib.request
 
import truststore
from google.transit import gtfs_realtime_pb2
 
truststore.inject_into_ssl()  # same HTTPS fix as in stops.py
 
VEHICLES_URL = "https://www3.septa.org/gtfsrt/septa-pa-us/Vehicle/rtVehiclePosition.pb"
 
 
def fetch_feed() -> gtfs_realtime_pb2.FeedMessage:
    """Download the live vehicle feed and decode it."""
    # Raw bytes straight into memory (nothing saved to disk).
    data = urllib.request.urlopen(VEHICLES_URL, timeout=20).read()
 
    # Decode the binary format into Python objects.
    feed = gtfs_realtime_pb2.FeedMessage()
    feed.ParseFromString(data)
    return feed
 
 
def main() -> None:
    feed = fetch_feed()
 
    print(f"{len(feed.entity)} entities, feed timestamp {feed.header.timestamp}")
 
    shown = 0
    for entity in feed.entity:
        if not entity.HasField("vehicle"):
            continue  # some entities describe other things, not buses
        v = entity.vehicle
        print(
            f"Route {v.trip.route_id}  bus {v.vehicle.id}  "
            f"{v.position.latitude:.5f}, {v.position.longitude:.5f}"
        )
        shown += 1
        if shown == 10:
            break
 
 
if __name__ == "__main__":
    main()
 