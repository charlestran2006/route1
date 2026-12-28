"""Save each route's line and stop ids as JSON for the web map."""

import json
from collections import Counter, defaultdict
from pathlib import Path

from route1.stops import download_gtfs, read_bus_table

OUT_PATH = Path("web") / "routes.json"


def main() -> None:
    download_gtfs()

    trip_route = {}
    shape_counts = Counter()
    for trip in read_bus_table("trips.txt"):
        trip_route[trip["trip_id"]] = trip["route_id"]
        if trip["shape_id"]:
            key = (trip["route_id"], trip.get("direction_id", ""), trip["shape_id"])
            shape_counts[key] += 1

    # Keep the most common shape for each route and direction.
    best = {}
    for (route_id, direction, shape_id), _ in shape_counts.most_common():
        best.setdefault((route_id, direction), shape_id)

    wanted = set(best.values())
    points = defaultdict(list)
    for row in read_bus_table("shapes.txt"):
        if row["shape_id"] in wanted:
            points[row["shape_id"]].append((
                int(row["shape_pt_sequence"]),
                round(float(row["shape_pt_lon"]), 5),
                round(float(row["shape_pt_lat"]), 5),
            ))

    route_stops = defaultdict(set)
    for row in read_bus_table("stop_times.txt"):
        route_stops[trip_route[row["trip_id"]]].add(row["stop_id"])

    routes = {}
    for (route_id, _), shape_id in best.items():
        route = routes.setdefault(
            route_id,
            {"id": route_id, "lines": [], "stop_ids": sorted(route_stops[route_id])},
        )
        route["lines"].append([[lon, lat] for _, lon, lat in sorted(points[shape_id])])

    OUT_PATH.parent.mkdir(exist_ok=True)
    with OUT_PATH.open("w", encoding="utf-8") as f:
        json.dump(list(routes.values()), f)
    print(f"Wrote {len(routes)} routes to {OUT_PATH}")


if __name__ == "__main__":
    main()