import time
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from app.config import settings
from app.models import Base

logger = logging.getLogger(__name__)

def create_db_engine(max_retries: int = 10, retry_delay_sec: int = 3):
    """
    Create the database engine with retry logic.
    Handles the case where the DB container starts after this service.
    """
    for attempt in range(1, max_retries + 1):
        try:
            engine = create_engine(
                settings.DATABASE_URL,
                pool_pre_ping=True,        # Verify connections before using
                pool_size=5,
                max_overflow=10,
                echo=(settings.LOG_LEVEL == "DEBUG")
            )
            # Test the connection
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Database connection established.")
            return engine
        except Exception as e:
            logger.warning(
                f"DB connection attempt {attempt}/{max_retries} failed: {e}. "
                f"Retrying in {retry_delay_sec}s..."
            )
            if attempt == max_retries:
                raise RuntimeError("Could not connect to database after max retries.") from e
            time.sleep(retry_delay_sec)

def init_database(engine):
    """
    Create all tables if they do not exist.
    Safe to run on every startup (idempotent).
    """
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized.")

# Create the engine and session factory
engine = create_db_engine()
init_database(engine)

SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

def get_db_session():
    """Dependency-style session getter (context manager friendly)."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
