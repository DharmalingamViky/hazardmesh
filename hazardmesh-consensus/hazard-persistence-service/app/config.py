from pathlib import Path
from pydantic_settings import BaseSettings

# Resolve .env from the repo root regardless of working directory
_ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

class Settings(BaseSettings):
    """
    All configuration is driven by environment variables.
    Defaults are set for local Docker testing.
    Simply override these via environment or .env file for cloud deployment.
    """

    # ── Kafka ──────────────────────────────────────────────────────────────
    KAFKA_BOOTSTRAP_SERVERS: str = "pkc-619z3.us-east1.gcp.confluent.cloud:9092"
    KAFKA_TOPIC: str = "confirmed_hazards"
    KAFKA_GROUP_ID: str = "hazard-persistence-group-local"
    KAFKA_AUTO_OFFSET_RESET: str = "earliest"

    # Confluent Cloud auth
    KAFKA_SECURITY_PROTOCOL: str = "SASL_SSL"
    KAFKA_SASL_MECHANISM: str = "PLAIN"
    KAFKA_SASL_USERNAME: str = ""
    KAFKA_SASL_PASSWORD: str = ""

    # ── Database ───────────────────────────────────────────────────────────
    DATABASE_URL: str = "postgresql://hazardmesh:hazardmesh123@localhost:5432/hazardmesh"

    # ── Severity Thresholds ────────────────────────────────────────────────
    LOW_THRESHOLD_REPORTS: int = 3
    MEDIUM_THRESHOLD_REPORTS: int = 7
    HIGH_THRESHOLD_REPORTS: int = 15

    LOW_MIN_VEHICLES: int = 2
    MEDIUM_MIN_VEHICLES: int = 3
    HIGH_MIN_VEHICLES: int = 5

    MIN_PROBABILITY: float = 0.50

    # ── Geo-Cell ───────────────────────────────────────────────────────────
    # 0.0003 degrees ≈ 33 meters. Adjust to widen/narrow the dedup radius.
    GEO_CELL_SIZE: float = 0.0003

    # ── General ────────────────────────────────────────────────────────────
    ENV: str = "local"
    LOG_LEVEL: str = "INFO"

    class Config:
        env_file = str(_ENV_FILE)
        extra = "ignore"

settings = Settings()
