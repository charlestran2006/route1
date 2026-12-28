"""Load SEPTA bus stops and find the ones closest to a point."""

import csv
import io
import math
import urllib.request
import zipfile
from pathlib import Path

import truststore

truststore.inject_into_ssl()

GTFS_URL = "https://github.com/septadev/GTFS/releases/latest/download/gtfs_public.zip"
ZIP_PATH = Path("data") / "gtfs_public.zip"


def download_gtfs(zip_path: Path = ZIP_PATH) -> None:
    """Download SEPTA's schedule data once and keep it in the data folder."""
    if zip_path.exists():
        return
    zip_path.parent.mkdir(exist_ok=True)
    print("Downloading SEPTA GTFS (about 25 MB)...")
    urllib.request.urlretrieve(GTFS_URL, zip_path)


def load_bus_stops(zip_path: Path = ZIP_PATH) -> list[dict]:
    """Read the real stops from stops.txt in the bus feed."""
    # location_type 0 (or blank) = a real stop; skip stairs, entrances, stations
    return [
        row
        for row in read_bus_table("stops.txt", zip_path)
        if row["location_type"] in ("", "0")
    ]

def read_bus_table(name: str, zip_path: Path = ZIP_PATH):
    """Yield the rows of one file in the bus feed, such as trips.txt."""
    with zipfile.ZipFile(zip_path) as outer:
        bus_zip_bytes = outer.read("google_bus.zip")
    with zipfile.ZipFile(io.BytesIO(bus_zip_bytes)) as bus:
        with bus.open(name) as f:
            yield from csv.DictReader(io.TextIOWrapper(f, encoding="utf-8-sig"))


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Distance in meters between two points on Earth (haversine formula)."""
    r = 6_371_000  # Earth's radius in meters
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def find_stops_near(
    stops: list[dict], lat: float, lon: float, limit: int = 5
) -> list[tuple[dict, float]]:
    """Return the `limit` closest stops as (stop, distance in meters), closest first."""
    if limit < 1:
        raise ValueError("limit must be at least 1")
    with_distance = [
        (stop, distance_m(lat, lon, float(stop["stop_lat"]), float(stop["stop_lon"])))
        for stop in stops
    ]
    with_distance.sort(key=lambda pair: pair[1])
    return with_distance[:limit]


def stops_within(
    stops: list[dict], lat: float, lon: float, radius_m: float
) -> list[tuple[dict, float]]:
    """Return every stop within `radius_m` meters as (stop, distance), closest first."""
    if radius_m < 0:
        raise ValueError("radius_m can't be negative")
    nearby = []
    for stop in stops:
        meters = distance_m(lat, lon, float(stop["stop_lat"]), float(stop["stop_lon"]))
        if meters <= radius_m:
            nearby.append((stop, meters))
    nearby.sort(key=lambda pair: pair[1])
    return nearby
