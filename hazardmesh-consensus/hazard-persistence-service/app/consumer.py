import json
import logging
import ssl
import time

from kafka import KafkaConsumer
from kafka.errors import NoBrokersAvailable

from app.config import settings
from app.schemas import IncomingHazardMessage
from app.processor import process_hazard_message
from app.database import SessionLocal

logger = logging.getLogger(__name__)

def build_kafka_consumer(max_retries: int = 10, retry_delay_sec: int = 5) -> KafkaConsumer:
    """
    Build Kafka consumer with retry logic and cloud/local config support.
    """
    kafka_config = {
        "bootstrap_servers": settings.KAFKA_BOOTSTRAP_SERVERS,
        "group_id": settings.KAFKA_GROUP_ID,
        "auto_offset_reset": settings.KAFKA_AUTO_OFFSET_RESET,
        "enable_auto_commit": False,  # Manual commit for reliability
        "value_deserializer": lambda m: json.loads(m.decode("utf-8")),
        "max_poll_interval_ms": 300_000,
        "session_timeout_ms": 30_000,
    }

    # Add SASL/SSL auth for Confluent Cloud (or any secured Kafka)
    if settings.KAFKA_SECURITY_PROTOCOL != "PLAINTEXT":
        ssl_context = ssl.create_default_context()
        kafka_config.update({
            "security_protocol": settings.KAFKA_SECURITY_PROTOCOL,
            "sasl_mechanism": settings.KAFKA_SASL_MECHANISM,
            "sasl_plain_username": settings.KAFKA_SASL_USERNAME,
            "sasl_plain_password": settings.KAFKA_SASL_PASSWORD,
            "ssl_context": ssl_context,
        })

    for attempt in range(1, max_retries + 1):
        try:
            consumer = KafkaConsumer(
                settings.KAFKA_TOPIC,
                **kafka_config
            )
            logger.info(
                f"Kafka consumer connected to [{settings.KAFKA_BOOTSTRAP_SERVERS}] "
                f"| Topic: {settings.KAFKA_TOPIC} "
                f"| Group: {settings.KAFKA_GROUP_ID}"
            )
            return consumer
        except NoBrokersAvailable as e:
            logger.warning(
                f"Kafka not available (attempt {attempt}/{max_retries}): {e}. "
                f"Retrying in {retry_delay_sec}s..."
            )
            if attempt == max_retries:
                raise RuntimeError("Could not connect to Kafka after max retries.") from e
            time.sleep(retry_delay_sec)

def start_consumer_loop():
    """
    Main consumer loop. Reads messages one-by-one and processes them.
    Commits offset only after successful DB write.
    """
    consumer = build_kafka_consumer()
    processed = 0
    errors = 0

    logger.info("Consumer loop started. Waiting for messages...")

    try:
        for kafka_message in consumer:
            try:
                raw = kafka_message.value

                logger.debug(
                    f"Received message | Partition: {kafka_message.partition} "
                    f"| Offset: {kafka_message.offset} | Raw: {raw}"
                )

                # Validate message schema
                message = IncomingHazardMessage(**raw)

                # Process with a fresh DB session per message
                db = SessionLocal()
                try:
                    result = process_hazard_message(message, db)
                    if result:
                        logger.info(
                            f"✅ Processed | Cell: {result.grid_cell_id} "
                            f"| Status: {result.status} "
                            f"| Severity: {result.severity} "
                            f"| Reports: {result.report_count} "
                            f"| Vehicles: {result.unique_vehicle_count}"
                        )
                        processed += 1
                finally:
                    db.close()

                # Commit offset after successful processing
                consumer.commit()

            except Exception as e:
                errors += 1
                logger.error(
                    f"Failed to process message at offset {kafka_message.offset}: {e}",
                    exc_info=True
                )
                # Commit anyway to avoid poison-pill messages blocking the queue
                consumer.commit()

    except KeyboardInterrupt:
        logger.info(
            f"Consumer stopped. Processed: {processed} | Errors: {errors}"
        )
    finally:
        consumer.close()
        logger.info("Kafka consumer closed.")
