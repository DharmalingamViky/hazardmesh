import logging
import sys
from app.config import settings
from app.consumer import start_consumer_loop

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO),
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)

if __name__ == "__main__":
    logger.info("=" * 60)
    logger.info(" HazardMesh — Persistence Service Starting")
    logger.info("=" * 60)
    logger.info(f"ENV              : {settings.ENV}")
    logger.info(f"Kafka Brokers    : {settings.KAFKA_BOOTSTRAP_SERVERS}")
    logger.info(f"Topic            : {settings.KAFKA_TOPIC}")
    logger.info(f"DB               : {settings.DATABASE_URL.split('@')[-1]}")  # Hide credentials
    logger.info(f"Geo Cell Size    : {settings.GEO_CELL_SIZE} degrees (~{settings.GEO_CELL_SIZE * 111_000:.0f}m)")
    logger.info(f"LOW  Threshold   : {settings.LOW_THRESHOLD_REPORTS} reports + {settings.LOW_MIN_VEHICLES} vehicles")
    logger.info(f"MED  Threshold   : {settings.MEDIUM_THRESHOLD_REPORTS} reports + {settings.MEDIUM_MIN_VEHICLES} vehicles")
    logger.info(f"HIGH Threshold   : {settings.HIGH_THRESHOLD_REPORTS} reports + {settings.HIGH_MIN_VEHICLES} vehicles")
    logger.info("=" * 60)

    start_consumer_loop()
