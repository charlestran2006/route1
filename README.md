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

```
uv run uvicorn route1.api:app --reload
```

Open http://localhost:8000/. This one server serves the map page and the API (`/vehicles` for the live blue buses, `/stops/near`). Don't use `python -m http.server`: it has no `/vehicles`, so no blue dots.

The orange stop dots come from `web/stops.json`; regenerate it with `uv run python scripts/export_stops.py`. MapLibre loads from a CDN, so no npm install is needed.

## Tests

```
uv run pytest
```
