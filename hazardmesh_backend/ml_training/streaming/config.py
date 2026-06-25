"""Streaming consumer configuration.

Constants are tuned for the POC (5 Hz sensor data, single vehicle).
Kafka credentials are loaded from .env via python-dotenv.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env from project root regardless of where the consumer is launched from.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_PROJECT_ROOT / ".env")


# --- Inference tuning ---
# Rolling window=50 in features.py + sequence_length=50 in the model.
# First 49 rows are bfilled (synthetic). 150 ensures the last seq_len=50 rows
# are fully converged real features. At ~5 Hz, this is a ~30s cold start.
WARMUP_SIZE = 150
SEQUENCE_LENGTH = 50
INFERENCE_EVERY_N = 5         # Predict every N messages (~1s at 5 Hz)
MIN_PROBABILITY = 0.5

# --- Dedup tuning ---
DEDUP_TIME_SECS = 10.0        # Same pothole within 10s → suppress
DEDUP_DISTANCE_M = 20.0       # Same pothole within 20m → suppress

# --- Buffer hygiene ---
BUFFER_TTL_SECS = 600         # Evict per-vehicle buffer if idle this long

# --- Artifact location ---
ARTIFACTS_DIR = _PROJECT_ROOT / "ml_training" / "notebooks" / "artifacts"

# --- Kafka ---
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "")
KAFKA_API_KEY = os.getenv("KAFKA_API_KEY", "")
KAFKA_API_SECRET = os.getenv("KAFKA_API_SECRET", "")
KAFKA_INPUT_TOPIC = os.getenv("KAFKA_INPUT_TOPIC", "vehicle-sensor-data")
KAFKA_OUTPUT_TOPIC = os.getenv("KAFKA_OUTPUT_TOPIC", "confirmed_hazards")
KAFKA_CONSUMER_GROUP = os.getenv("KAFKA_CONSUMER_GROUP", "pothole-detector-poc")


def consumer_config() -> dict:
    """Build confluent-kafka Consumer config."""
    return {
        "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
        "security.protocol": "SASL_SSL",
        "sasl.mechanisms": "PLAIN",
        "sasl.username": KAFKA_API_KEY,
        "sasl.password": KAFKA_API_SECRET,
        "group.id": KAFKA_CONSUMER_GROUP,
        "auto.offset.reset": "earliest",   # POC: replay from start if no offset
        "enable.auto.commit": False,       # We commit manually after publish
        "session.timeout.ms": 45000,
    }


def producer_config() -> dict:
    """Build confluent-kafka Producer config."""
    return {
        "bootstrap.servers": KAFKA_BOOTSTRAP_SERVERS,
        "security.protocol": "SASL_SSL",
        "sasl.mechanisms": "PLAIN",
        "sasl.username": KAFKA_API_KEY,
        "sasl.password": KAFKA_API_SECRET,
        "acks": "all",
    }


def assert_credentials_loaded() -> None:
    """Fail fast if .env wasn't loaded or required vars are missing."""
    missing = [
        name
        for name, value in [
            ("KAFKA_BOOTSTRAP_SERVERS", KAFKA_BOOTSTRAP_SERVERS),
            ("KAFKA_API_KEY", KAFKA_API_KEY),
            ("KAFKA_API_SECRET", KAFKA_API_SECRET),
        ]
        if not value
    ]
    if missing:
        raise RuntimeError(
            f"Missing required env vars: {missing}. "
            f"Copy .env.example to .env and fill in values."
        )
