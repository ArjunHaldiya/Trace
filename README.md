# Trace

A full-stack real-time vehicle event investigation dashboard built for 
privacy and safety engineers to investigate vehicle behavior during incidents.

## Dashboard

![VehicleTrace Dashboard](assets/dashboard.png)

## What it does

- Real-time event streaming via WebSockets — new events appear instantly
- Speed-over-time chart with red markers at critical events  
- Severity heatmap showing event patterns by hour of day
- Incident reconstruction API — auto-retrieves ±5 min context around any event
- Time-range filtering for historical investigation
- CSV export for legal and engineering teams
- 6-test Pytest suite covering all API endpoints

## Stack

Python · Django REST Framework · Django Channels · PostgreSQL · 
React · Recharts · Redis · Pytest · Docker

## Run it
```bash
# Start infrastructure
docker compose up -d

# Backend
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python3 manage.py migrate
python3 seed.py
python3 manage.py runserver 8000

# WebSocket server (new terminal)
daphne -p 8001 trace.asgi:application

# Live event simulator (new terminal)  
python3 manage.py simulate_live

# Frontend (new terminal)
cd dashboard && npm install && npm run dev
```

Dashboard at http://localhost:5173

## API endpoints

| Endpoint | Description |
|---|---|
| `GET /api/vehicles/` | All vehicles with event and anomaly counts |
| `GET /api/vehicles/{id}/events/?start=&end=` | Events in time window |
| `GET /api/vehicles/{id}/anomalies/` | Critical events only |
| `GET /api/vehicles/{id}/summary/` | Aggregate stats |
| `GET /api/vehicles/{id}/incident/?timestamp=` | ±5 min context window |
| `GET /api/vehicles/{id}/heatmap/` | Severity by hour of day |
| `GET /api/vehicles/{id}/export/` | CSV download |
| `WS ws://localhost:8001/ws/vehicles/{id}/events/` | Live event stream |

## Design decisions

**Why WebSockets over polling?**
Polling adds latency proportional to interval — a 5-second poll means up 
to 5 seconds before a critical event appears. WebSockets push events 
instantly, which matters when investigators are watching a live incident.

**Why incident reconstruction?**
Investigators need context around critical events, not just the event itself. 
Automating the ±5 minute window retrieval eliminates the manual query every 
investigator runs today.

**Why a severity heatmap?**
Patterns invisible in event logs become obvious in aggregate — "this vehicle 
consistently has critical events between 2am-4am" is a finding that changes 
an investigation.

**Why bulk_create for seeding?**
1000 inserts in one query vs 1000 individual queries. Same pattern used 
in production data pipelines under write load.

## Tests
```bash
pytest tests/ -v
```

6 tests covering vehicle list, event filtering, anomaly detection, 
summary accuracy, and CSV export.