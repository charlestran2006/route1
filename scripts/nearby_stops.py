"""Print the 5 SEPTA bus stops closest to a spot in Philly."""
 
from route1.stops import download_gtfs, find_stops_near, load_bus_stops
 
MY_LAT = 39.93800290822955  # cat cafe
MY_LON = -75.15474170198654
 
 
def main() -> None:
    download_gtfs()
    stops = load_bus_stops()
    print(f"Loaded {len(stops)} bus stops")
    for stop, meters in find_stops_near(stops, MY_LAT, MY_LON):
        print(f"{meters:6.0f} m  {stop['stop_name']} (stop {stop['stop_id']})")
 
 
if __name__ == "__main__":
    main()
 