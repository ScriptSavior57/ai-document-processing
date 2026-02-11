import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Optional

from app.application.dtos.base_response import (
    ApplicationPaginationMetaDto,
)
from app.application.dtos.room_dtos import (
    ApplicationRoomCreateRequestDto,
    ApplicationRoomExpandResponseDto,
    ApplicationRoomExportResponseDto,
    ApplicationRoomListRequestDto,
    ApplicationRoomPaginatedResponseDto,
    ApplicationRoomResponseDto,
    ApplicationRoomUpdateRequestDto,
)
from app.application.mappers.job_mapper import JobMapper
from app.application.mappers.room_mapper import RoomMapper
from app.domain.models.room_models import (
    DomainRoomFilterModel,
)
from app.domain.services.job_service_impl import DomainJobServiceImpl
from app.domain.services.room_service_impl import DomainRoomServiceImpl
from app.infrastructure.repositories.building_repository_impl import (
    BuildingRepositoryImpl,
)
from app.infrastructure.repositories.job_repository_impl import (
    JobRepositoryImpl,
)
from app.infrastructure.repositories.room_repository_impl import RoomRepositoryImpl

logger = logging.getLogger(__name__)


class ApplicationRoomServiceInterface(ABC):
    @abstractmethod
    def get_rooms(self) -> List[ApplicationRoomExpandResponseDto]:
        """Get all rooms."""
        pass

    @abstractmethod
    def get_rooms_paginated(
        self, request: ApplicationRoomListRequestDto
    ) -> ApplicationRoomPaginatedResponseDto:
        """Get paginated rooms with optional filtering."""
        pass

    @abstractmethod
    def get_room(self, room_id: str) -> Optional[ApplicationRoomExpandResponseDto]:
        """Get a room by ID."""
        pass

    @abstractmethod
    def create_room(
        self, payload: ApplicationRoomCreateRequestDto
    ) -> ApplicationRoomExpandResponseDto:
        """Create a new room."""
        pass

    @abstractmethod
    def update_room(
        self, room_id: str, payload: ApplicationRoomUpdateRequestDto
    ) -> Optional[ApplicationRoomExpandResponseDto]:
        """Update an existing room."""
        pass

    @abstractmethod
    def delete_room(self, room_id: str) -> bool:
        """Delete a room by ID."""
        pass


class ApplicationRoomServiceImpl(ApplicationRoomServiceInterface):
    def __init__(self, room_service: DomainRoomServiceImpl = None, db_session = None):
        """
        Initialize the room service implementation.

        Args:
            room_service: Optional domain room service implementation
            db_session: Required database session to use
        """
        # Require db_session to prevent connection leaks
        if db_session is None:
            raise ValueError("db_session is required")

        logger.debug("RoomServiceImpl initialized with provided session")

        if room_service:
            self._room_service = room_service
            job_repository = JobRepositoryImpl(db_session)
            building_repository = BuildingRepositoryImpl(db_session)
            self._job_service = DomainJobServiceImpl(
                job_repository,
                building_repository=building_repository,
            )
        else:
            # Create repository with valid db session
            room_repository = RoomRepositoryImpl(db_session)
            self._room_service = DomainRoomServiceImpl(room_repository)
            job_repository = JobRepositoryImpl(db_session)
            building_repository = BuildingRepositoryImpl(db_session)
            self._job_service = DomainJobServiceImpl(
                job_repository,
                building_repository=building_repository,
            )

        # Store reference to repository for direct access when needed
        self._room_repository = self._room_service._repository
        self._db = db_session

    def get_rooms(self) -> list[ApplicationRoomExpandResponseDto]:
        """Get all rooms"""
        domain_rooms = self._room_service.get_rooms()
        return [
            RoomMapper.to_application_room_expand_response_dto(room) for room in domain_rooms
        ]

    def get_rooms_paginated(
        self, request: ApplicationRoomListRequestDto
    ) -> ApplicationRoomPaginatedResponseDto:
        """
        Get paginated rooms with optional filtering and expansion.

        Args:
            request: DTO containing pagination and filter parameters
            expand: Whether to return expanded room DTOs

        Returns:
            Paginated response with room DTOs and metadata
        """
        # Extract pagination parameters
        page = request.page
        count_per_page = request.countPerPage

        # Extract filter parameters if provided
        filter_params = None
        if request.filter:
            filter_params = DomainRoomFilterModel(
                search=request.filter.search,
                job_id=request.filter.jobId,
                # floor_id=request.filter.floorId,
                deleted=request.filter.deleted,
                # expand parameter is ignored in domain logic
            )

        # Pagination happens in application layer
        domain_rooms, total_count = self._room_repository.get_rooms_paginated(
            page=page,
            count_per_page=count_per_page,
            filter_params=filter_params
        )

        # Calculate total pages
        total_pages = (total_count + count_per_page - 1) // count_per_page if total_count > 0 else 0

        # Always return expanded room DTOs for paginated response
        # The expand parameter is kept in the API for backward compatibility but no longer affects logic
        room_dtos = [
            RoomMapper.to_application_room_expand_response_dto_legacy(room)
            for room in domain_rooms
        ]

        # Create pagination metadata
        meta = ApplicationPaginationMetaDto(
            page=page,
            countPerPage=count_per_page,
            totalPages=total_pages,
            totalCount=total_count
        )
        # Return paginated response
        return ApplicationRoomPaginatedResponseDto(
            meta=meta,
            items=room_dtos
        )

    def get_simple_room(self, room_id: str) -> Optional[ApplicationRoomResponseDto]:
        """
        Get a single room by ID.

        Args:
            room_id: The ID of the room to retrieve

        Returns:
            Room DTO or None if not found
        """
        try:
            domain_room = self._room_service.get_room(room_id)
            return RoomMapper.to_application_room_response_dto(domain_room)
        except ValueError:
            return None

    def get_room(self, room_id: str) -> Optional[ApplicationRoomExpandResponseDto]:
        """
        Get a single room by ID.

        Args:
            room_id: The ID of the room to retrieve

        Returns:
            Room DTO or None if not found
        """
        try:
            room_data = self._room_service.get_room(room_id)
            project_data = self._job_service.get_job(room_data.job_id)
            return RoomMapper.to_application_room_expand_response_dto(room_data, JobMapper.to_application_job_response_dto(project_data))
        except ValueError:
            return None

    def create_room(
        self, payload: ApplicationRoomCreateRequestDto
    ) -> ApplicationRoomExpandResponseDto:
        """
        Create a new room.

        Args:
            payload: DTO containing room creation data

        Returns:
            Created room DTO
        """
        domain_payload = RoomMapper.to_domain_room_create_model(payload)
        domain_room = self._room_service.create_room(domain_payload)

        # If drawingId is provided, create drawing-room relation with default polygon
        if payload.drawingId:
            from app.application.dtos.drawing_room_dtos import (
                DrawingRoomCreateRequestDto,
            )
            from app.application.services.drawing_room_service_impl import (
                DrawingRoomService,
            )

            drawing_room_service = DrawingRoomService(db=self._db)
            relation_payload = DrawingRoomCreateRequestDto(
                drawingId=payload.drawingId,
                roomId=domain_room.id,
                pointsPt=[0, 0, 100, 0, 100, 100, 0, 100]
            )
            drawing_room_service.create_drawing_room(relation_payload)

        created_room_data = self.get_room(domain_room.id)
        return created_room_data

    def update_room(
        self, room_id: str, payload: ApplicationRoomUpdateRequestDto
    ) -> Optional[ApplicationRoomExpandResponseDto]:
        """
        Update an existing room.

        Args:
            room_id: ID of the room to update
            payload: DTO containing room update data

        Returns:
            Updated room DTO or None if room not found
        """
        try:
            domain_payload = RoomMapper.to_domain_room_update_model(payload, room_id)
            domain_room = self._room_service.update_room(room_id, domain_payload)
            updated_room_data = self.get_room(domain_room.id)
            return updated_room_data
        except ValueError:
            return None

    def delete_room(self, room_id: str) -> bool:
        """
        Soft delete a room by setting the deleted_at timestamp.

        Args:
            room_id: ID of the room to delete

        Returns:
            True if successfully deleted, False otherwise
        """
        try:
            self._room_service.delete_room(room_id)
            return True
        except ValueError:
            return False

    def soft_delete_room(self, room_id: str) -> bool:
        """
        Soft delete a room by setting the deleted_at timestamp.

        Args:
            room_id: ID of the room to delete

        Returns:
            True if successfully deleted, False otherwise
        """
        try:
            self._room_service.soft_delete_room(room_id)
            return True
        except ValueError:
            return False

    def export_rooms_by_job_id(self, job_id: str) -> ApplicationRoomExportResponseDto:
        """Export all rooms for a specific job"""
        # Get rooms from domain service
        rooms = self._room_service.export_rooms_by_job_id(job_id)

        # Convert to application DTOs
        room_dtos = []
        for room in rooms:
            dto = RoomMapper.to_application_room_response_dto(room)
            room_dtos.append(dto)

        # Create export response
        return ApplicationRoomExportResponseDto(
            job_id=job_id,
            total_count=len(room_dtos),
            rooms=room_dtos,
            exported_at=datetime.now()
        )
