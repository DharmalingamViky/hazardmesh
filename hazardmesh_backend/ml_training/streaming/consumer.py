"""Streaming pothole-detection consumer.

Run:
    python -m ml_training.streaming.consumer

Reads vehicle sensor messages from KAFKA_INPUT_TOPIC, maintains a per-vehicle
sliding buffer, runs the trained ILSTM+LBP model on each new window, and
publishes confirmed pothole detections to KAFKA_OUTPUT_TOPIC.
"""

from __future__ import annotations

import json
import logging
import signal
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Any

import pandas as pd
from confluent_kafka import Consumer, KafkaError, Producer

from ml_training.inference import PotholeInferenceEngine
from ml_training.streaming.config import (
    ARTIFACTS_DIR,
    BUFFER_TTL_SECS,
    INFERENCE_EVERY_N,
    KAFKA_INPUT_TOPIC,
    KAFKA_OUTPUT_TOPIC,
    MIN_PROBABILITY,
    WARMUP_SIZE,
    assert_credentials_loaded,
    consumer_config,
    producer_config,
)
from ml_training.streaming.dedup import DedupTracker

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
log = logging.getLogger("pothole-consumer")


REQUIRED_FLAT_FIELDS = (
    "timestamp",
    "latitude",
    "longitude",
    "speed",
    "accelerometerX",
    "accelerometerY",
    "accelerometerZ",
    "gyroX",
    "gyroY",
    "gyroZ",
)


def flatten_message(payload: dict[str, Any]) -> dict[str, float]:
    """Flatten producer's nested JSON into the model's flat schema.

    Producer format:
        {
          "timestamp": 1492638964.5,
          "latitude": ..., "longitude": ..., "speed": ...,
          "accelerometer": {"x": ..., "y": ..., "z": ...},
          "gyroscope":     {"x": ..., "y": ..., "z": ...},
          ...
        }
    """
    accel = payload.get("accelerometer") or {}
    gyro = payload.get("gyroscope") or payload.get("gyro") or {}
    return {
        "timestamp": float(payload["timestamp"]),
        "latitude": float(payload["latitude"]),
        "longitude": float(payload["longitude"]),
        "speed": float(payload.get("speed", 0.0)),
        "accelerometerX": float(accel["x"]),
        "accelerometerY": float(accel["y"]),
        "accelerometerZ": float(accel["z"]),
        "gyroX": float(gyro["x"]),
        "gyroY": float(gyro["y"]),
        "gyroZ": float(gyro["z"]),
    }


class VehicleBuffers:
    """Per-vehicle ring buffer with TTL-based eviction."""

    def __init__(self, maxlen: int = WARMUP_SIZE, ttl_secs: float = BUFFER_TTL_SECS):
        self._maxlen = maxlen
        self._ttl = ttl_secs
        self._buffers: dict[str, deque[dict[str, float]]] = defaultdict(
            lambda: deque(maxlen=self._maxlen)
        )
        self._last_seen: dict[str, float] = {}
        self._msg_count: dict[str, int] = defaultdict(int)

    def append(self, vehicle_id: str, row: dict[str, float]) -> deque[dict[str, float]]:
        self._buffers[vehicle_id].append(row)
        self._last_seen[vehicle_id] = time.monotonic()
        self._msg_count[vehicle_id] += 1
        return self._buffers[vehicle_id]

    def msg_count(self, vehicle_id: str) -> int:
        return self._msg_count[vehicle_id]

    def evict_stale(self) -> int:
        now = time.monotonic()
        stale = [
            vid for vid, ts in self._last_seen.items() if now - ts > self._ttl
        ]
        for vid in stale:
            self._buffers.pop(vid, None)
            self._last_seen.pop(vid, None)
            self._msg_count.pop(vid, None)
        return len(stale)


def build_detection_event(
    vehicle_id: str,
    prediction: dict,
    sensor_timestamp: float,
) -> dict:
    return {
        "vehicle_id": vehicle_id,
        "latitude": prediction["latitude"],
        "longitude": prediction["longitude"],
        "pothole_probability": prediction["pothole_probability"],
        "label": prediction["label"],
        "sensor_timestamp": sensor_timestamp,
        "detected_at": datetime.now(timezone.utc).isoformat(),
    }


def _delivery_report(err, msg) -> None:
    if err is not None:
        log.error("Publish failed: %s", err)
    else:
        log.debug(
            "Published to %s [%d] @ offset %d",
            msg.topic(),
            msg.partition(),
            msg.offset(),
        )


def run() -> None:
    assert_credentials_loaded()

    log.info("Loading model from %s", ARTIFACTS_DIR)
    engine = PotholeInferenceEngine(ARTIFACTS_DIR)
    log.info("Model loaded on device: %s", engine.device)

    consumer = Consumer(consumer_config())
    producer = Producer(producer_config())
    buffers = VehicleBuffers()
    dedup = DedupTracker()

    consumer.subscribe([KAFKA_INPUT_TOPIC])
    log.info(
        "Subscribed to %s, publishing detections to %s",
        KAFKA_INPUT_TOPIC,
        KAFKA_OUTPUT_TOPIC,
    )

    running = True

    def _shutdown(signum, _frame):
        nonlocal running
        log.info("Received signal %s — shutting down", signum)
        running = False

    signal.signal(signal.SIGINT, _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    last_evict = time.monotonic()
    detections_published = 0
    messages_processed = 0

    try:
        while running:
            msg = consumer.poll(timeout=1.0)
            if msg is None:
                producer.poll(0)
                if time.monotonic() - last_evict > BUFFER_TTL_SECS:
                    evicted = buffers.evict_stale()
                    if evicted:
                        log.info("Evicted %d idle vehicle buffer(s)", evicted)
                    last_evict = time.monotonic()
                continue

            if msg.error():
                if msg.error().code() == KafkaError._PARTITION_EOF:
                    continue
                log.error("Kafka error: %s", msg.error())
                continue

            try:
                key = msg.key()
                vehicle_id = key.decode("utf-8") if key else "unknown"
                payload = json.loads(msg.value())
                row = flatten_message(payload)

                buf = buffers.append(vehicle_id, row)
                messages_processed += 1

                if (
                    len(buf) >= WARMUP_SIZE
                    and buffers.msg_count(vehicle_id) % INFERENCE_EVERY_N == 0
                ):
                    buffer_df = pd.DataFrame(list(buf))
                    result = engine.predict_single(buffer_df, MIN_PROBABILITY)
                    if result is not None and dedup.should_publish(
                        vehicle_id,
                        result["latitude"],
                        result["longitude"],
                        row["timestamp"],
                    ):
                        event = build_detection_event(
                            vehicle_id, result, row["timestamp"]
                        )
                        producer.produce(
                            topic=KAFKA_OUTPUT_TOPIC,
                            key=vehicle_id.encode("utf-8"),
                            value=json.dumps(event).encode("utf-8"),
                            on_delivery=_delivery_report,
                        )
                        producer.poll(0)
                        dedup.record(
                            vehicle_id,
                            result["latitude"],
                            result["longitude"],
                            row["timestamp"],
                        )
                        detections_published += 1
                        log.info(
                            "Pothole detected: vehicle=%s prob=%.4f @ (%.6f,%.6f)",
                            vehicle_id,
                            result["pothole_probability"],
                            result["latitude"],
                            result["longitude"],
                        )

                consumer.commit(msg, asynchronous=True)

            except Exception:
                log.exception("Failed to process message — skipping and committing")
                try:
                    consumer.commit(msg, asynchronous=True)
                except Exception:
                    log.exception("Commit after error also failed")

    finally:
        log.info(
            "Shutting down. Processed=%d Published=%d",
            messages_processed,
            detections_published,
        )
        try:
            producer.flush(10)
        except Exception:
            log.exception("Producer flush failed")
        try:
            consumer.close()
        except Exception:
            log.exception("Consumer close failed")
        log.info("Goodbye.")


if __name__ == "__main__":
    run()
