# Streaming Pothole Detection — Run Guide

End-to-end pipeline: Kafka sensor stream → ILSTM+1D-LBP classifier → confirmed-hazards topic.

## Architecture

```
producer.py → [vehicle-sensor-data] → consumer.py → [confirmed_hazards]
   (CSV replay)                          (per-vehicle buffer + model)
```

- **Input topic** `vehicle-sensor-data`: raw sensor messages, keyed by `vehicle_id`.
- **Output topic** `confirmed_hazards`: pothole detections, keyed by `vehicle_id`.
- **Model**: trained ILSTM + 1D-LBP, ~168k params, loaded from [ml_training/notebooks/artifacts/](../ml_training/notebooks/artifacts/).

## Prerequisites

- Python 3.14 + `uv`
- Confluent Cloud cluster with `vehicle-sensor-data` and `confirmed_hazards` topics
- API key/secret with read on input topic and write on output topic

## One-time setup

```bash
uv sync                          # install deps
cp .env.example .env             # then fill in real Kafka credentials
```

Required env vars (see [.env.example](../.env.example)):
- `KAFKA_BOOTSTRAP_SERVERS`
- `KAFKA_API_KEY` / `KAFKA_API_SECRET`
- `KAFKA_INPUT_TOPIC` (default `vehicle-sensor-data`)
- `KAFKA_OUTPUT_TOPIC` (default `confirmed_hazards`)
- `KAFKA_CONSUMER_GROUP` (default `pothole-detector-poc`)

## Run the pipeline

Two terminals, both with the venv active.

### Terminal 1 — consumer (start first)

```bash
source .venv/bin/activate
python -m ml_training.streaming.consumer
```

Wait for: `Subscribed to vehicle-sensor-data, publishing detections to confirmed_hazards`.

### Terminal 2 — producer

```bash
source .venv/bin/activate

# Recommended first run: fast smoke test (~16s)
python localdev/producer.py --speedup 10 --limit 800

# Full trip1 replay at real time (~7 min)
python localdev/producer.py

# Other trips / faster replay
python localdev/producer.py ml_training/data/pothole-clf/Pothole/trip2_sensors.csv --speedup 5
```

Producer flags:
- `csv` — CSV path (default: `trip1_sensors.csv`)
- `--vehicle-id` — message key (default: `vehicle_trip_1`)
- `--speedup` — time scale (default `1.0` = real-time)
- `--topic` — override `KAFKA_INPUT_TOPIC`
- `--limit` — stop after N messages

## What to expect

- **Cold start**: first 150 messages buffered silently (~30s real-time at 5Hz).
- **Detections** logged as: `Pothole detected: vehicle=... prob=0.xxxx @ (lat,lon)`.
- **Trip1 ground truth**: 129 raw detections → ~12–15 unique after dedup.

Each published `confirmed_hazards` message:

```json
{
  "vehicle_id": "vehicle_trip_1",
  "latitude": 40.446327,
  "longitude": -79.949580,
  "pothole_probability": 0.9982,
  "label": "pothole",
  "sensor_timestamp": 1492639065.7,
  "detected_at": "2026-06-24T14:30:05+00:00"
}
```

## Tuning knobs

Edit [ml_training/streaming/config.py](../ml_training/streaming/config.py):

| Constant | Default | Meaning |
|---|---|---|
| `WARMUP_SIZE` | 150 | Min buffer rows before predicting (rolling window=50 + seq=50 + headroom) |
| `SEQUENCE_LENGTH` | 50 | Model input window |
| `INFERENCE_EVERY_N` | 5 | Predict every N messages |
| `MIN_PROBABILITY` | 0.5 | Publish threshold |
| `DEDUP_TIME_SECS` | 10 | Suppress duplicates within this time (per vehicle) |
| `DEDUP_DISTANCE_M` | 20 | Suppress duplicates within this distance (per vehicle) |
| `BUFFER_TTL_SECS` | 600 | Evict idle vehicle buffer after this long |

## Stopping

`Ctrl+C` in either terminal. The consumer flushes the producer, commits offsets, and closes the group cleanly.

## Troubleshooting

| Symptom | Likely cause |
|---|---|
| `Missing required env vars` | `.env` not loaded — confirm file exists at project root |
| Consumer silent forever | Buffer under 150 rows — check producer is actually sending |
| `SASL authentication error` | Bad API key/secret or wrong bootstrap server |
| No detections on trip1 | Verify model artifacts in [ml_training/notebooks/artifacts/](../ml_training/notebooks/artifacts/) |
| Duplicate detections | Tune `DEDUP_TIME_SECS` / `DEDUP_DISTANCE_M` upward |

## Known POC limitations

- Producer hardcodes single vehicle — multi-vehicle untested.
- No DLQ: malformed messages logged and skipped.
- No schema registry: raw JSON.
- Probability is uncalibrated model confidence, not a true probability.
