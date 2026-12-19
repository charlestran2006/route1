"""Step 2: print the 5 SEPTA bus stops closest to a spot in Philly."""

import csv
import io
import math
import urllib.request
import zipfile
from pathlib import Path

import truststore

truststore.inject_into_ssl()

GTFS_URL = "https://github.com/septadev/GTFS/releases/latest/download/gtfs_public.zip"
DATA_DIR = Path("data")
ZIP_PATH = DATA_DIR / "gtfs_public.zip"

# Change these to a spot you know (right-click a place in Google Maps to copy them).
MY_LAT = 39.93800290822955  # get a gato (cat cafe)
MY_LON = -75.15474170198654


def download_gtfs() -> None:
    """Download SEPTA's schedule data once and keep it in the data folder."""
    if ZIP_PATH.exists():
        return
    DATA_DIR.mkdir(exist_ok=True)
    print("Downloading SEPTA GTFS (about 25 MB)...")
    urllib.request.urlretrieve(GTFS_URL, ZIP_PATH)


def load_bus_stops() -> list[dict]:
    """Read stops.txt from the bus feed (a zip inside the zip)."""
    with zipfile.ZipFile(ZIP_PATH) as outer:
        bus_zip_bytes = outer.read("google_bus.zip")
    with (
        zipfile.ZipFile(io.BytesIO(bus_zip_bytes)) as bus,
        bus.open("stops.txt") as f,
    ):
        reader = csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))
        # location_type 0 (or blank) = a real stop; skip stairs, entrances, stations
        return [row for row in reader if row["location_type"] in ("", "0")]


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distance in meters between two points on Earth (haversine formula)."""
    r = 6_371_000  # Earth's radius in meters
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def main() -> None:
    download_gtfs()
    stops = load_bus_stops()
    print(f"Loaded {len(stops)} bus stops")

    for stop in stops:
        stop["distance"] = distance_m(
            MY_LAT, MY_LON, float(stop["stop_lat"]), float(stop["stop_lon"])
        )

    closest = sorted(stops, key=lambda s: s["distance"])[:5]
    for stop in closest:
        print(f"{stop['distance']:6.0f} m  {stop['stop_name']} (stop {stop['stop_id']})")


if __name__ == "__main__":
    main()
