# Design notes

1. Medallion layers: Spark batch reads bronze/silver and writes silver and gold back to Delta on MinIO. Streaming does not touch the lake.
2. Bronze keeps an untouched copy of the data, taken before NiFi validates and cleans, so any run can be replayed from raw.
3. Cache-aside: the API checks Redis first, on a miss reads MongoDB and stores the result in Redis with a TTL. Spark never writes to Redis.
4. Real-time push: the API watches MongoDB change streams on `windowed_stats` and `trending_alerts` and forwards new documents over WebSocket.
5. Replay: MovieLens timestamps are historical, so NiFi restamps event time to now. Otherwise windows and the 10-minute watermark drop every event.
