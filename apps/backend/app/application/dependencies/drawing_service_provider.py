from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.services.drawing_service_impl import ApplicationDrawingServiceImpl
from app.db.session import get_db
from app.domain.services.drawing_service import DrawingServiceImpl
from app.infrastructure.repositories.drawing_repository_impl import (
    DrawingRepositoryImpl,
)


def get_drawing_service(db: Session = Depends(get_db)) -> ApplicationDrawingServiceImpl:
    """
    Dependency provider for the drawing service.

    Args:
        db: Database session

    Returns:
        ApplicationDrawingServiceImpl: Drawing service implementation
    """
    # Create repository
    drawing_repository = DrawingRepositoryImpl(db)

    # Create domain service
    domain_drawing_service = DrawingServiceImpl(drawing_repository)

    # Create application service
    return ApplicationDrawingServiceImpl(domain_drawing_service)
