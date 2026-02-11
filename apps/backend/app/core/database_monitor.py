"""
Database connection monitoring and health check utilities.
"""
import logging
import time
from contextlib import contextmanager
from typing import Dict, Optional

from sqlalchemy import text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class DatabaseMonitor:
    """Monitor database connections and query performance."""

    def __init__(self, engine: Engine):
        self.engine = engine
        self.connection_stats = {
            'total_connections': 0,
            'active_connections': 0,
            'failed_connections': 0,
            'slow_queries': 0,
            'last_health_check': None,
        }

    def get_connection_pool_status(self) -> Dict:
        """Get current connection pool status."""
        pool = self.engine.pool
        return {
            'pool_size': pool.size(),
            'checked_in': pool.checkedin(),
            'checked_out': pool.checkedout(),
            'overflow': pool.overflow(),
            'invalid': pool.invalid(),
        }

    def health_check(self) -> bool:
        """Perform database health check."""
        try:
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                result.fetchone()
                self.connection_stats['last_health_check'] = time.time()
                return True
        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

    @contextmanager
    def monitor_query(self, query_name: str = "unknown"):
        """Context manager to monitor query execution time."""
        start_time = time.time()
        try:
            yield
        except Exception as e:
            logger.error(f"Query {query_name} failed: {e}")
            raise
        finally:
            execution_time = time.time() - start_time
            if execution_time > 1.0:  # Log slow queries (> 1 second)
                logger.warning(f"Slow query detected: {query_name} took {execution_time:.2f}s")
                self.connection_stats['slow_queries'] += 1

    def log_connection_stats(self):
        """Log current connection statistics."""
        pool_status = self.get_connection_pool_status()
        logger.info(f"Database connection pool status: {pool_status}")
        logger.info(f"Connection stats: {self.connection_stats}")


# Global monitor instance
_monitor: Optional[DatabaseMonitor] = None


def initialize_monitor(engine: Engine):
    """Initialize the global database monitor."""
    global _monitor
    _monitor = DatabaseMonitor(engine)
    return _monitor


def get_monitor() -> Optional[DatabaseMonitor]:
    """Get the global database monitor instance."""
    return _monitor


@contextmanager
def monitored_session(session: Session, operation_name: str = "unknown"):
    """Context manager for monitored database sessions."""
    monitor = get_monitor()
    if monitor:
        monitor.connection_stats['active_connections'] += 1

    try:
        if monitor:
            with monitor.monitor_query(operation_name):
                yield session
        else:
            yield session
    except Exception as e:
        if monitor:
            monitor.connection_stats['failed_connections'] += 1
        logger.error(f"Database operation {operation_name} failed: {e}")
        raise
    finally:
        if monitor:
            monitor.connection_stats['active_connections'] -= 1
            monitor.connection_stats['total_connections'] += 1
