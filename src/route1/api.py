"""route1's web API. Run it with: uv run uvicorn route1.api:app --reload"""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from route1.stops import download_gtfs, find_stops_near, load_bus_stops
from route1.vehicles import fetch_vehicles


class NearbyStop(BaseModel):
    id: str
    name: str
    lat: float
    lon: float
    distance_m: float


class Vehicle(BaseModel):
    route_id: str
    vehicle_id: str
    lat: float
    lon: float
    timestamp: int


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once when the server starts: load all stops into memory.
    download_gtfs()
    app.state.stops = load_bus_stops()
    yield


app = FastAPI(title="route1", lifespan=lifespan)


@app.get("/stops/near", response_model=list[NearbyStop])
def stops_near(
    lat: float = Query(ge=-90, le=90),
    lon: float = Query(ge=-180, le=180),
    limit: int = Query(default=5, ge=1, le=50),
):
    """The closest stops to a point, closest first."""
    results = find_stops_near(app.state.stops, lat, lon, limit)
    return [
        NearbyStop(
            id=stop["stop_id"],
            name=stop["stop_name"],
            lat=float(stop["stop_lat"]),
            lon=float(stop["stop_lon"]),
            distance_m=round(meters, 1),
        )
        for stop, meters in results
    ]


@app.get("/vehicles", response_model=list[Vehicle])
def vehicles():
    """Every bus that is reporting its position right now."""
    try:
        return fetch_vehicles()
    except OSError as error:  # network trouble, SEPTA down, timeout
        raise HTTPException(status_code=502, detail="SEPTA's live feed is unavailable") from error


# Serve the map page at "/". This goes LAST so the API routes above win first.
WEB_DIR = Path(__file__).resolve().parents[2] / "web"
app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
