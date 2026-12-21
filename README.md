# route1
bus detour webapp!

## Setup

Requires Python 3.12+.

**With [uv](https://docs.astral.sh/uv/) (recommended):**

```
uv sync
```

**With pip:**

```
python -m venv .venv
.venv\Scripts\activate        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

## Run the map

Generate the stop data (downloads the SEPTA GTFS feed), then serve the `web` folder:

```
uv run python scripts/export_stops.py     # or: python scripts/export_stops.py
cd web
python -m http.server 8000
```

Open http://localhost:8000/. The map library (MapLibre) loads from a CDN, so no npm install is needed.

## Tests

```
uv run pytest
```
