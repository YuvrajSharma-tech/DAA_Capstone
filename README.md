# CourierOS — Smart Courier Planning System

A working capstone demonstration that combines parcel sorting, 0/1 knapsack dynamic programming, Dijkstra shortest paths and nearest-neighbor TSP route planning. The frontend is built with **React + Vite** and the backend is **Python (standard library only)**.

## What works

- Change the number of vehicles (1–8) and payload capacity (kg) and recalculate the entire dispatch plan.
- Add, edit or delete parcels. Parcel weight, deadline, priority and destination are editable.
- Deadline-first sorting with priority as a tie-breaker.
- 0/1 Knapsack DP selects a feasible high-value parcel set for each vehicle.
- Complete weighted customer graph with a depot and customer nodes. The graph changes when destinations/parcel data change.
- Dijkstra computes shortest distances; nearest-neighbor TSP approximation creates a separate depot-returning route for each assigned vehicle.
- Dashboard shows fleet load, routes, parcel queue, graph, algorithm timings and optimization notes.
- Export current inputs and results to JSON.

## Requirements

- Python 3.9 or newer
- Node.js 18 or newer and npm
- No Python packages are required.

## Run locally (Windows)

**Terminal 1 — Python API**

```powershell
cd courier_planner_react
python backend/server.py
```

The API runs at `http://localhost:8000`. Keep this terminal open.

**Terminal 2 — React frontend**

```powershell
cd courier_planner_react/frontend
npm install
npm run dev
```

Open the URL printed by Vite, normally `http://127.0.0.1:5173`.

> If PowerShell says `python` is not recognized, try `py backend/server.py`. If port 8000 is busy, stop the other process or run `set PORT=8001` (Command Prompt) / `$env:PORT=8001` (PowerShell) and update `frontend/vite.config.js` proxy target to `http://127.0.0.1:8001`.

## Run locally (macOS / Linux)

```bash
cd courier_planner_react
python3 backend/server.py
```

In another terminal:

```bash
cd courier_planner_react/frontend
npm install
npm run dev
```

## Project structure

```text
courier_planner_react/
├── backend/
│   ├── server.py             # API + sorting, DP, Dijkstra, TSP algorithms
│   └── requirements.txt      # no external Python dependencies
├── data/
│   └── sample_parcels.json   # editable sample input
├── docs/
│   ├── PROJECT_REPORT.md     # phase-wise capstone report
│   └── API_AND_ALGORITHMS.md # algorithm and API notes
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx          # React UI and interactions
│       └── style.css
└── README.md
```

## API

- `GET /api/health` — API health check.
- `GET /api/sample` — sample parcels and destination list.
- `POST /api/plan` — accepts `{ "parcels": [...], "vehicles": 2, "capacity": 12 }` and returns sorted parcels, fleet assignments, graph, routes and measured runtimes.

## Notes / assumptions

- Distances are straight-line Euclidean distances on a synthetic 0–100 coordinate plane, not live road distances. This keeps the project self-contained and repeatable for a DAA demonstration.
- Each vehicle has the same capacity. The backend runs a 0/1 knapsack DP on the remaining parcels for each vehicle in sequence.
- Parcel value combines priority and an earlier-deadline bonus. The chosen parcel set maximizes that score without exceeding the vehicle's weight capacity.
- The route planner is an approximation, not an exact TSP solver. It selects the nearest unvisited stop and returns to the depot.
- Runtime values are local measurements and naturally vary between runs and machines.

## Performance Lab charts
The Performance Lab shows adjacent-bar runtime histograms, sample-by-sample line graphs, and vehicle-wise Knapsack/TSP runtime comparisons. Changing parcel data, vehicle count, or capacity triggers fresh measurements. Sorting depends mainly on parcel count; Dijkstra depends on delivery graph size; capacity primarily affects Knapsack; fleet size affects per-vehicle planning work.
