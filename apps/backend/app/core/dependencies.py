"""
Centralized dependency injection for application services, domain services, and repositories.

This module provides FastAPI dependency functions for all services used in the API routers.
All service instantiation logic is centralized here to ensure consistent session management
and prevent duplicate instantiation.
"""
from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.services.drawing_equipment_service_impl import (
    DrawingEquipmentService,
)
from app.application.services.drawing_figure_service_impl import (
    DrawingFigureServiceImpl,
)
from app.application.services.drawing_floor_service_impl import DrawingFloorService
from app.application.services.drawing_room_service_impl import DrawingRoomService
from app.application.services.drawing_service_impl import DrawingApplicationService
from app.application.services.equipment_figure_service_impl import (
    ApplicationEquipmentFigureServiceImpl,
)
from app.application.services.equipment_room_service_impl import (
    ApplicationEquipmentRoomServiceImpl,
)
from app.application.services.equipment_service_impl import (
    ApplicationEquipmentServiceImpl,
)
from app.application.services.file_service_impl import ApplicationFileServiceImpl
from app.application.services.floor_room_service_impl import FloorRoomService
from app.application.services.floor_service_impl import ApplicationFloorService
from app.application.services.generation_service_impl import (
    ApplicationGenerationServiceImpl,
)
from app.application.services.job_service_impl import ApplicationJobServiceImpl
from app.application.services.room_service_impl import ApplicationRoomServiceImpl
from app.application.services.table_figure_service_impl import (
    ApplicationTableFigureServiceImpl,
)
from app.application.services.user_service_impl import ApplicationUserServiceImpl
from app.db.session import get_db
from app.domain.services.drawing_equipment_service_impl import (
    DomainDrawingEquipmentServiceImpl,
)
from app.domain.services.drawing_figure_service_impl import (
    DomainDrawingFigureServiceImpl,
)
from app.domain.services.drawing_floor_service_impl import DomainDrawingFloorServiceImpl
from app.domain.services.equipment_figure_service_impl import (
    DomainEquipmentFigureServiceImpl,
)
from app.domain.services.equipment_room_service_impl import (
    DomainEquipmentRoomServiceImpl,
)
from app.domain.services.floor_room_service_impl import DomainFloorRoomServiceImpl
from app.domain.services.room_service_impl import DomainRoomServiceImpl
from app.domain.services.table_figure_service_impl import DomainTableFigureServiceImpl
from app.infrastructure.repositories.drawing_equipment_relations_repository_impl import (
    DrawingEquipmentRelationsRepositoryImpl,
)
from app.infrastructure.repositories.drawing_figure_relations_repository_impl import (
    DrawingFigureRelationsRepositoryImpl,
)
from app.infrastructure.repositories.drawing_floor_repository_impl import (
    DrawingFloorRepositoryImpl,
)
from app.infrastructure.repositories.equipment_figure_repository_impl import (
    EquipmentFigureRepositoryImpl,
)
from app.infrastructure.repositories.equipment_room_repository_impl import (
    EquipmentRoomRepositoryImpl,
)
from app.infrastructure.repositories.floor_repository_impl import FloorRepositoryImpl
from app.infrastructure.repositories.floor_room_repository_impl import (
    FloorRoomRepositoryImpl,
)
from app.infrastructure.repositories.job_repository_impl import JobRepositoryImpl
from app.infrastructure.repositories.room_repository_impl import RoomRepositoryImpl
from app.infrastructure.repositories.table_figure_repository_impl import (
    TableFigureRepositoryImpl,
)

# ============================================================================
# Service Providers
# ============================================================================


class UserServiceProvider:
    """Service provider that creates ApplicationUserServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._user_service = None
        self._job_repository = None

    def get_user_service(self) -> ApplicationUserServiceImpl:
        """Get or create the user service with proper session management"""
        if self._user_service is None:
            self._user_service = ApplicationUserServiceImpl(db_session=self._db)
        return self._user_service

    def get_job_repository(self) -> JobRepositoryImpl:
        """Get or create the job repository with proper session management"""
        if self._job_repository is None:
            self._job_repository = JobRepositoryImpl(self._db)
        return self._job_repository


class JobServiceProvider:
    """Service provider that creates ApplicationJobServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None
        self._job_repository = None

    def get_service(self) -> ApplicationJobServiceImpl:
        """Get or create the job service with proper session management"""
        if self._service is None:
            self._service = ApplicationJobServiceImpl(db_session=self._db)
        return self._service

    def get_job_repository(self) -> JobRepositoryImpl:
        """Get or create the job repository with proper session management"""
        if self._job_repository is None:
            self._job_repository = JobRepositoryImpl(self._db)
        return self._job_repository


class DrawingServiceProvider:
    """Service provider that creates DrawingApplicationService with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> DrawingApplicationService:
        """Get or create the drawing service"""
        if self._service is None:
            self._service = DrawingApplicationService(self._db)
        return self._service


class RoomServiceProvider:
    """Service provider that creates ApplicationRoomServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationRoomServiceImpl:
        """Get or create the room service with proper session management"""
        if self._service is None:
            self._service = ApplicationRoomServiceImpl(db_session=self._db)
        return self._service


class FloorServiceProvider:
    """Service provider that creates ApplicationFloorService with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationFloorService:
        """Get or create the floor service with proper session management"""
        if self._service is None:
            self._service = ApplicationFloorService(db_session=self._db)
        return self._service


class EquipmentServiceProvider:
    """Service provider that creates ApplicationEquipmentServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationEquipmentServiceImpl:
        """Get or create the equipment service with proper session management"""
        if self._service is None:
            self._service = ApplicationEquipmentServiceImpl(db_session=self._db)
        return self._service


class TableFigureServiceProvider:
    """Service provider that creates ApplicationTableFigureServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationTableFigureServiceImpl:
        """Get or create the table_figure service with proper session management"""
        if self._service is None:
            self._service = ApplicationTableFigureServiceImpl(db_session=self._db)
        return self._service


class GenerationServiceProvider:
    """Service provider that creates ApplicationGenerationServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationGenerationServiceImpl:
        """Get or create the generation service with proper session management"""
        if self._service is None:
            self._service = ApplicationGenerationServiceImpl(db_session=self._db)
        return self._service


class FileServiceProvider:
    """Service provider that creates ApplicationFileServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationFileServiceImpl:
        """Get or create the file service with proper session management"""
        if self._service is None:
            self._service = ApplicationFileServiceImpl(db_session=self._db)
        return self._service


class DrawingRoomServiceProvider:
    """Service provider that creates DrawingRoomService with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> DrawingRoomService:
        """Get or create the drawing room service"""
        if self._service is None:
            self._service = DrawingRoomService(self._db)
        return self._service


class DrawingFloorServiceProvider:
    """Service provider that creates DrawingFloorService with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> DrawingFloorService:
        """Get or create the drawing floor service"""
        if self._service is None:
            # Create service chain with shared session
            drawing_floor_repository = DrawingFloorRepositoryImpl(self._db)
            floor_repository = FloorRepositoryImpl(self._db)

            domain_drawing_floor_service = DomainDrawingFloorServiceImpl(drawing_floor_repository)

            drawing_service = DrawingApplicationService(self._db)
            floor_service = ApplicationFloorService(floor_repository, self._db)

            self._service = DrawingFloorService(
                domain_drawing_floor_service=domain_drawing_floor_service,
                drawing_service=drawing_service,
                floor_service=floor_service
            )
        return self._service


class DrawingFigureServiceProvider:
    """Service provider that creates DrawingFigureServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> DrawingFigureServiceImpl:
        """Get or create the drawing figure service"""
        if self._service is None:
            # Create service chain with shared session
            drawing_figure_repository = DrawingFigureRelationsRepositoryImpl(self._db)
            table_figure_repository = TableFigureRepositoryImpl(self._db)

            domain_drawing_figure_service = DomainDrawingFigureServiceImpl(drawing_figure_repository)
            domain_table_figure_service = DomainTableFigureServiceImpl(table_figure_repository)

            drawing_service = DrawingApplicationService(self._db)
            table_figure_service = ApplicationTableFigureServiceImpl(domain_table_figure_service)

            self._service = DrawingFigureServiceImpl(
                domain_drawing_figure_service=domain_drawing_figure_service,
                drawing_service=drawing_service,
                figure_service=table_figure_service
            )
        return self._service


class DrawingEquipmentServiceProvider:
    """Service provider that creates DrawingEquipmentService with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> DrawingEquipmentService:
        """Get or create the drawing equipment service"""
        if self._service is None:
            # Create service chain with shared session
            drawing_equipment_repository = DrawingEquipmentRelationsRepositoryImpl(self._db)
            domain_drawing_equipment_service = DomainDrawingEquipmentServiceImpl(drawing_equipment_repository)
            drawing_service = DrawingApplicationService(self._db)
            equipment_service = ApplicationEquipmentServiceImpl(db_session=self._db)
            self._service = DrawingEquipmentService(domain_drawing_equipment_service, drawing_service, equipment_service)
        return self._service


class FloorRoomServiceProvider:
    """Service provider that creates FloorRoomService with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> FloorRoomService:
        """Get or create the floor room service"""
        if self._service is None:
            # Create service chain with shared session
            floor_room_repository = FloorRoomRepositoryImpl(self._db)
            floor_repository = FloorRepositoryImpl(self._db)
            room_repository = RoomRepositoryImpl(self._db)

            domain_floor_room_service = DomainFloorRoomServiceImpl(floor_room_repository)
            domain_room_service = DomainRoomServiceImpl(room_repository)

            floor_service = ApplicationFloorService(floor_repository=floor_repository, db_session=self._db)
            room_service = ApplicationRoomServiceImpl(room_service=domain_room_service, db_session=self._db)

            self._service = FloorRoomService(
                domain_floor_room_service=domain_floor_room_service,
                floor_service=floor_service,
                room_service=room_service
            )
        return self._service


class EquipmentRoomServiceProvider:
    """Service provider that creates ApplicationEquipmentRoomServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationEquipmentRoomServiceImpl:
        """Get or create the equipment room service"""
        if self._service is None:
            # Create service chain with shared session
            equipment_room_repository = EquipmentRoomRepositoryImpl(self._db)
            room_repository = RoomRepositoryImpl(self._db)

            equipment_room_domain_service = DomainEquipmentRoomServiceImpl(equipment_room_repository)
            room_domain_service = DomainRoomServiceImpl(room_repository)

            equipment_service = ApplicationEquipmentServiceImpl(db_session=self._db)
            room_service = ApplicationRoomServiceImpl(room_service=room_domain_service, db_session=self._db)

            self._service = ApplicationEquipmentRoomServiceImpl(
                equipment_room_domain_service=equipment_room_domain_service,
                element_service=equipment_service,
                room_service=room_service,
            )
        return self._service


class EquipmentFigureServiceProvider:
    """Service provider that creates ApplicationEquipmentFigureServiceImpl with proper session management"""

    def __init__(self, db: Session):
        self._db = db
        self._service = None

    def get_service(self) -> ApplicationEquipmentFigureServiceImpl:
        """Get or create the equipment figure service"""
        if self._service is None:
            # Create service chain with shared session
            repository = EquipmentFigureRepositoryImpl(self._db)
            domain_service = DomainEquipmentFigureServiceImpl(repository)
            self._service = ApplicationEquipmentFigureServiceImpl(domain_service)
        return self._service


# ============================================================================
# Dependency Functions
# ============================================================================


def getUserService(db: Session = Depends(get_db)) -> ApplicationUserServiceImpl:
    """Dependency to get the user service with proper session management"""
    provider = UserServiceProvider(db)
    return provider.get_user_service()


def getUserServiceProvider(db: Session = Depends(get_db)) -> UserServiceProvider:
    """Dependency to get the full service provider for complex validation scenarios"""
    return UserServiceProvider(db)


def getJobService(db: Session = Depends(get_db)) -> ApplicationJobServiceImpl:
    """Dependency to get the job service with proper session management"""
    provider = JobServiceProvider(db)
    return provider.get_service()


def getJobServiceProvider(db: Session = Depends(get_db)) -> JobServiceProvider:
    """Dependency to get the job service provider"""
    return JobServiceProvider(db)


def getDrawingService(db: Session = Depends(get_db)) -> DrawingApplicationService:
    """Dependency to get the drawing service with proper session management"""
    provider = DrawingServiceProvider(db)
    return provider.get_service()


def getRoomService(db: Session = Depends(get_db)) -> ApplicationRoomServiceImpl:
    """Dependency to get the room service with proper session management"""
    provider = RoomServiceProvider(db)
    return provider.get_service()


def getFloorService(db: Session = Depends(get_db)) -> ApplicationFloorService:
    """Dependency to get the floor service with proper session management"""
    provider = FloorServiceProvider(db)
    return provider.get_service()


def getEquipmentService(db: Session = Depends(get_db)) -> ApplicationEquipmentServiceImpl:
    """Dependency to get the equipment service with proper session management"""
    provider = EquipmentServiceProvider(db)
    return provider.get_service()


def getTableFigureService(db: Session = Depends(get_db)) -> ApplicationTableFigureServiceImpl:
    """Dependency to get the table_figure service with proper session management"""
    provider = TableFigureServiceProvider(db)
    return provider.get_service()


def getGenerationService(db: Session = Depends(get_db)) -> ApplicationGenerationServiceImpl:
    """Dependency to get the generation service with proper session management"""
    provider = GenerationServiceProvider(db)
    return provider.get_service()


def getFileService(db: Session = Depends(get_db)) -> ApplicationFileServiceImpl:
    """Dependency to get the file service with proper session management"""
    provider = FileServiceProvider(db)
    return provider.get_service()


def get_drawing_room_service(db: Session = Depends(get_db)) -> DrawingRoomService:
    """Dependency to get the drawing room service with proper session management"""
    provider = DrawingRoomServiceProvider(db)
    return provider.get_service()


def get_drawing_floor_service(db: Session = Depends(get_db)) -> DrawingFloorService:
    """Dependency to get the drawing floor service with proper session management"""
    provider = DrawingFloorServiceProvider(db)
    return provider.get_service()


def get_drawing_figure_service(db: Session = Depends(get_db)) -> DrawingFigureServiceImpl:
    """Dependency to get the drawing figure service with proper session management"""
    provider = DrawingFigureServiceProvider(db)
    return provider.get_service()


def get_drawing_equipment_service(db: Session = Depends(get_db)) -> DrawingEquipmentService:
    """Dependency to get the drawing equipment service with proper session management"""
    provider = DrawingEquipmentServiceProvider(db)
    return provider.get_service()


def get_floor_room_service(db: Session = Depends(get_db)) -> FloorRoomService:
    """Dependency to get the floor room service with proper session management"""
    provider = FloorRoomServiceProvider(db)
    return provider.get_service()


def get_equipment_room_service(db: Session = Depends(get_db)) -> ApplicationEquipmentRoomServiceImpl:
    """Dependency to get the equipment room service with proper session management"""
    provider = EquipmentRoomServiceProvider(db)
    return provider.get_service()


def get_equipment_figure_service(db: Session = Depends(get_db)) -> ApplicationEquipmentFigureServiceImpl:
    """Dependency to get the equipment figure service with proper session management"""
    provider = EquipmentFigureServiceProvider(db)
    return provider.get_service()
