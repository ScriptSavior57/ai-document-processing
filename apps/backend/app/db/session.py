# === DB Connection Leak Fix Helper ===
import logging
from contextlib import contextmanager
from typing import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import Environment, get_config

# Initialize database monitor
from app.core.database_monitor import initialize_monitor

config = get_config()
DB_URL = config.database.url

# Enable SQL query logging only in local environment
enable_sql_logging = config.environment == Environment.LOCAL

# Add connection pool configuration to prevent connection exhaustion
engine = create_engine(
    DB_URL,
    echo=enable_sql_logging,
    pool_size=10,              # Number of connections to maintain in the pool
    max_overflow=20,           # Additional connections beyond pool_size
    pool_timeout=30,           # Timeout when getting connection from pool
    pool_recycle=3600,         # Recycle connections after 1 hour
    pool_pre_ping=True,        # Validate connections before use
    connect_args={
        "charset": "utf8mb4",
        "autocommit": False,
        "connect_timeout": 60,
        "read_timeout": 30,
        "write_timeout": 30,
    }
)
DBSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

monitor = initialize_monitor(engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency function that yields db sessions
    """
    db = DBSession()
    try:
        yield db
    finally:
        db.close()


def get_monitored_db(operation_name: str = "unknown") -> Generator[Session, None, None]:
    """
    Dependency function that yields monitored db sessions for debugging connection issues
    """
    from app.core.database_monitor import monitored_session

    db = DBSession()
    try:
        with monitored_session(db, operation_name):
            yield db
    finally:
        db.close()


def get_connection_status():
    """Get current database connection pool status for monitoring."""
    if monitor:
        return monitor.get_connection_pool_status()
    return {"error": "Monitor not initialized"}


def log_connection_stats():
    """Log current connection statistics."""
    if monitor:
        monitor.log_connection_stats()
    else:
        print("Database monitor not initialized")

logger = logging.getLogger(__name__)

@contextmanager
def get_db_context():
    """
    Context manager for proper session management.
    Ensures session is always closed even if exceptions occur.
    """
    gen = get_db()
    db = next(gen)
    logger.debug("Database session created via context manager")
    try:
        yield db
    finally:
        try:
            gen.close()
            logger.debug("Database session closed via context manager")
        except Exception as e:
            logger.error(f"Error closing database session: {e}")
