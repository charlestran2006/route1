"""Save every SEPTA bus stop as a small JSON file for the web map."""

import json
from pathlib import Path

from route1.stops import download_gtfs, load_bus_stops

OUT_PATH = Path("web") / "stops.json"


def main() -> None:
    download_gtfs()
    stops = load_bus_stops()

    # Keep only what the map needs, with lat/lon as real numbers.
    slim_stops = [
        {
            "id": stop["stop_id"],
            "name": stop["stop_name"],
            "lat": float(stop["stop_lat"]),
            "lon": float(stop["stop_lon"]),
        }
        for stop in stops
    ]

    OUT_PATH.parent.mkdir(exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(slim_stops, f)  # no indent: smaller file, faster page load

    print(f"Wrote {len(slim_stops)} stops to {OUT_PATH}")


if __name__ == "__main__":
    main()


