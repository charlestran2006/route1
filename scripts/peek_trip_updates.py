import urllib.request

import truststore
from google.transit import gtfs_realtime_pb2

truststore.inject_into_ssl()

URL = "https://www3.septa.org/gtfsrt/septa-pa-us/Trip/rtTripUpdates.pb"

feed = gtfs_realtime_pb2.FeedMessage()
feed.ParseFromString(urllib.request.urlopen(URL, timeout=20).read())

print(len(feed.entity), "entities")
print(feed.entity[0])