from sqlalchemy.orm import Session

from app.core.config import DatabaseConfig, get_config


class BaseMySqlRepository:
    def __init__(self, session: Session):
        """Initialize the repository with a provided database session."""
        config: DatabaseConfig = get_config().database
        self._config = config
        self.session = session
