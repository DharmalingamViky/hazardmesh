"""
Mock data producer for local testing.
Simulates multiple vehicles reporting the same potholes at nearby (not exact) locations.

Run this separately to feed test data into the confirmed_hazards topic.

Usage:
    python -m mock.producer
"""

import json
import time
import random
import logging
from datetime import datetime, timezone
from kafka import KafkaProducer
from kafka.errors import NoBrokersAvailable

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# Kafka Config (matches docker-compose)
BOOTSTRAP_SERVERS = "localhost:9092"
TOPIC = "confirmed_hazards"

# Simulated real pothole locations in Pittsburgh (based on PVS dataset coordinates)
# These are the "true" pothole centers. Each vehicle will report nearby with jitter.
KNOWN_POTHOLES = [
    {"name": "Pothole A — Forbes Ave", "lat": 40.446327, "lon": -79.949580},
    {"name": "Pothole B — Bigelow Blvd", "lat": 40.452100, "lon": -79.944200},
    {"name": "Pothole C — Fifth Ave", "lat": 40.443800, "lon": -79.958900},
    {"name": "Pothole D — Craig Street", "lat": 40.448900, "lon": -79.946100},
    {"name": "Pothole E — Baum Blvd", "lat": 40.457200, "lon": -79.939800},
]

# Simulated fleet
FLEET_SIZE = 10
VEHICLES = [f"vehicle_{str(i).zfill(3)}" for i in range(1, FLEET_SIZE + 1)]

# GPS jitter range (approximately ±10 meters)
GPS_JITTER = 0.00009

def generate_mock_message(pothole: dict, vehicle_id: str) -> dict:
    """
    Generate a single mock pothole report with realistic GPS jitter.
    """
    # Add GPS jitter to simulate real-world variance
    lat = pothole["lat"] + random.uniform(-GPS_JITTER, GPS_JITTER)
    lon = pothole["lon"] + random.uniform(-GPS_JITTER, GPS_JITTER)

    # Probability between 0.75 and 0.999 to simulate varying detection confidence
    probability = round(random.uniform(0.75, 0.999), 4)

    return {
        "vehicle_id": vehicle_id,
        "latitude": round(lat, 7),
        "longitude": round(lon, 7),
        "pothole_probability": probability,
        "label": "pothole",
        "detected_at": datetime.now(timezone.utc).isoformat()
    }

def run_mock_producer():
    """
    Runs in three phases:
    Phase 1: Rapid burst — ensures all 5 potholes get enough reports to trigger all thresholds.
    Phase 2: Slow drip  — simulates ongoing real-world traffic.
    Phase 3: New pothole — adds a new location mid-stream to test dynamic discovery.
    """
    logger.info("Connecting to Kafka...")

    try:
        producer = KafkaProducer(
            bootstrap_servers=BOOTSTRAP_SERVERS,
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            acks="all",
            retries=3
        )
    except NoBrokersAvailable:
        logger.error("Could not connect to Kafka. Is Docker running? Run: docker-compose up -d")
        return

    logger.info(f"Connected. Publishing mock data to topic: {TOPIC}")
    logger.info("=" * 60)
    logger.info(f"Simulating {len(VEHICLES)} vehicles across {len(KNOWN_POTHOLES)} potholes")
    logger.info("=" * 60)

    sent = 0

    # ── Phase 1: Burst to trigger all threshold levels ─────────────────────
    logger.info("Phase 1: Burst — triggering LOW, MEDIUM, and HIGH thresholds...")
    for pothole in KNOWN_POTHOLES:
        logger.info(f"  Simulating reports for: {pothole['name']}")

        # Send 20 reports per pothole from 8 different vehicles
        for i in range(20):
            vehicle = random.choice(VEHICLES)
            message = generate_mock_message(pothole, vehicle)
            producer.send(TOPIC, message)
            sent += 1

            # Log every 5 messages
            if i % 5 == 0:
                logger.info(
                    f"  [{pothole['name']}] Sent {i + 1}/20 reports "
                    f"| Vehicle: {vehicle} "
                    f"| Prob: {message['pothole_probability']}"
                )
            time.sleep(0.2)

    producer.flush()
    logger.info(f"Phase 1 complete. {sent} messages sent.")
    logger.info("Waiting 5 seconds before Phase 2...")
    time.sleep(5)

    # ── Phase 2: Slow drip — simulate ongoing traffic ──────────────────────
    logger.info("Phase 2: Slow drip — simulating ongoing vehicle reports...")
    for round_num in range(5):
        for pothole in KNOWN_POTHOLES:
            vehicle = random.choice(VEHICLES)
            message = generate_mock_message(pothole, vehicle)
            producer.send(TOPIC, message)
            sent += 1
            logger.info(
                f"  Drip [{pothole['name']}] | Vehicle: {vehicle} | "
                f"Prob: {message['pothole_probability']}"
            )
            time.sleep(1.0)

    producer.flush()
    logger.info(f"Phase 2 complete.")
    logger.info("Waiting 3 seconds before Phase 3...")
    time.sleep(3)

    # ── Phase 3: New mid-stream pothole ────────────────────────────────────
    logger.info("Phase 3: Injecting a brand-new pothole location mid-stream...")
    new_pothole = {"name": "Pothole F — New Discovery", "lat": 40.460100, "lon": -79.934500}
    for i in range(10):
        vehicle = random.choice(VEHICLES[:5])  # Only 5 vehicles discover it
        message = generate_mock_message(new_pothole, vehicle)
        producer.send(TOPIC, message)
        sent += 1
        logger.info(
            f"  [{new_pothole['name']}] Report {i + 1}/10 "
            f"| Vehicle: {vehicle} | Prob: {message['pothole_probability']}"
        )
        time.sleep(0.5)

    producer.flush()
    producer.close()
    logger.info("=" * 60)
    logger.info(f"Mock producer complete. Total messages sent: {sent}")
    logger.info("=" * 60)

if __name__ == "__main__":
    run_mock_producer()
