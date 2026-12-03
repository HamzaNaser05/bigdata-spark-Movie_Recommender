# Movie Recommender

Real-time movie rating analytics and an LSH-based recommender on MovieLens 32M.

NiFi -> Kafka -> Spark (Structured Streaming, SQL, MinHash LSH) -> MongoDB / Redis -> Express API -> React dashboard.

![Architecture](docs/architecture.png)

## Stack
Scala 2.13, Spark 4.x, Apache NiFi, Kafka (KRaft), MinIO + Delta Lake, MongoDB 7, Redis, Express.js, React (Vite), Docker Compose.

## Getting started
1. Copy `.env.example` to `.env` and fill in your values.
2. Download MovieLens 32M into `data/raw/` (see `data/README.md`).
3. `docker compose up -d`

## Repo layout
| Folder | Purpose |
| --- | --- |
| `docs/` | Architecture diagram, design notes, data contracts |
| `data/` | Local datasets (not tracked by git) |
| `scripts/` | One-off helpers, e.g. `fetch_tmdb.py` |
| `infra/` | Config for NiFi, Kafka, MinIO, Mongo |
| `spark/` | Scala jobs: streaming, batch, LSH |
| `backend/` | Express.js API and WebSocket |
| `frontend/` | React dashboard |
