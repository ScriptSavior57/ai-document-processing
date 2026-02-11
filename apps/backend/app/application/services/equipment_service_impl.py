import logging
from abc import ABC, abstractmethod
from datetime import datetime
from typing import Optional

from sqlalchemy.orm import Session

from app.application.dtos.equipment_dtos import (
    ApplicationEquipmentCreateRequestDto,
    ApplicationEquipmentExportResponseDto,
    ApplicationEquipmentListRequestDto,
    ApplicationEquipmentPaginatedResponseDto,
    ApplicationEquipmentResponseDto,
    ApplicationEquipmentUpdateRequestDto,
)
from app.application.mappers.equipment_mapper import EquipmentMapper
from app.domain.services.equipment_service_impl import DomainEquipmentServiceImpl
from app.infrastructure.repositories.equipment_repository_impl import (
    EquipmentRepositoryImpl,
)


class ApplicationEquipmentServiceInterface(ABC):
    """Interface for the application equipment service."""

    @abstractmethod
    def get_equipment(self, equipment_id: str) -> ApplicationEquipmentResponseDto:
        """Get an equipment by ID."""
        pass

    @abstractmethod
    def get_equipments(
        self, request: Optional[ApplicationEquipmentListRequestDto] = None
    ) -> ApplicationEquipmentPaginatedResponseDto:
        """Get a list of equipments with pagination and filtering."""
        pass

    @abstractmethod
    def create_equipment(
        self, equipment: ApplicationEquipmentCreateRequestDto
    ) -> ApplicationEquipmentResponseDto:
        """Create a new Equipment."""
        pass

    @abstractmethod
    def update_equipment(
        self, equipment_id: str, equipment: ApplicationEquipmentUpdateRequestDto
    ) -> ApplicationEquipmentResponseDto:
        """Update an existing Equipment."""
        pass

    @abstractmethod
    def delete_equipment(self, equipment_id: str) -> None:
        """Delete an equipment by ID (soft delete)."""
        pass

    @abstractmethod
    def soft_delete_equipment(self, equipment_id: str) -> None:
        """Soft delete an equipment by setting the deleted_at timestamp."""
        pass

    @abstractmethod
    def permanently_delete_equipment(self, equipment_id: str) -> None:
        """Permanently delete an equipment from the database."""
        pass

logger = logging.getLogger(__name__)

class ApplicationEquipmentServiceImpl(ApplicationEquipmentServiceInterface):
    """Implementation of the equipment application service."""

    def __init__(self, db_session: Optional[Session] = None):
        """Initialize with domain service."""
        # Require db_session to prevent connection leaks
        if db_session is None:
            raise ValueError("db_session is required")

        self._db = db_session
        logger.debug("EquipmentServiceImpl initialized with provided session")

        # Initialize repository and domain service
        equipment_repository = EquipmentRepositoryImpl(self._db)
        self._domain_equipment_service = DomainEquipmentServiceImpl(equipment_repository)

    def get_equipment(self, equipment_id: str) -> ApplicationEquipmentResponseDto:
        """Get an equipment by id."""
        domain_equipment = self._domain_equipment_service.get_equipment(equipment_id)
        if not domain_equipment:
            raise ValueError(f"Equipment with id {equipment_id} not found")

        return EquipmentMapper.to_application_equipment_response_dto(domain_equipment)

    def get_equipments(
        self, request: Optional[ApplicationEquipmentListRequestDto] = None
    ) -> ApplicationEquipmentPaginatedResponseDto:
        """Get a list of equipments with pagination and filtering."""
        # Default request if none provided
        if request is None:
            request = ApplicationEquipmentListRequestDto()

        # Map application DTOs to domain models
        domain_pagination = EquipmentMapper.to_domain_equipment_pagination_model(
            request.pagination
        )
        domain_filter = None
        if request.filter:
            domain_filter = EquipmentMapper.to_domain_equipment_filter_model(request.filter)

        # Call domain service with pagination
        equipments, updated_pagination = self._domain_equipment_service.get_equipments_paginated(
            pagination=domain_pagination,
            filter_params=domain_filter,
        )

        # Return basic DTOs - no longer using expand logic
        return EquipmentMapper.to_paginated_response(
            equipments=equipments,
            page=updated_pagination.page,
            count_per_page=updated_pagination.count_per_page,
            total_count=updated_pagination.total
        )

    # Removed _batch_fetch_related_entities method - no longer using extended relations

    def create_equipment(
        self, equipment: ApplicationEquipmentCreateRequestDto
    ) -> ApplicationEquipmentResponseDto:
        """Create a new Equipment."""
        domain_equipment = EquipmentMapper.to_domain_equipment_create_model(equipment)
        created_equipment = self._domain_equipment_service.create_equipment(domain_equipment)

        return EquipmentMapper.to_application_equipment_response_dto(created_equipment)

    def update_equipment(
        self, equipment_id: str, equipment: ApplicationEquipmentUpdateRequestDto
    ) -> ApplicationEquipmentResponseDto:
        """Update an existing Equipment."""
        domain_equipment = EquipmentMapper.to_domain_equipment_update_model(
            equipment_id, equipment
        )
        updated_equipment = self._domain_equipment_service.update_equipment(
            equipment_id, domain_equipment
        )

        if not updated_equipment:
            raise ValueError(
                f"Equipment with id {equipment_id} not found or could not be updated"
            )

        return EquipmentMapper.to_application_equipment_response_dto(updated_equipment)

    def delete_equipment(self, equipment_id: str) -> None:
        """Soft delete an equipment (set deleted_at timestamp)."""
        success = self._domain_equipment_service.delete_equipment(equipment_id)

        if not success:
            raise ValueError(
                f"Equipment with id {equipment_id} not found or could not be deleted"
            )

    def hard_delete_equipment(self, equipment_id: str) -> None:
        """Permanently delete an equipment from the database."""
        success = self._domain_equipment_service.hard_delete_equipment(equipment_id)

        if not success:
            raise ValueError(
                f"Equipment with id {equipment_id} not found or could not be permanently deleted"
            )

    def soft_delete_equipment(self, equipment_id: str) -> None:
        """
        DEPRECATED: Legacy method for backward compatibility. Use delete_equipment() instead.
        Soft delete an equipment (set deleted_at timestamp).
        """
        success = self._domain_equipment_service.soft_delete_equipment(equipment_id)

        if not success:
            raise ValueError(
                f"Equipment with id {equipment_id} not found or could not be soft deleted"
            )

    def permanently_delete_equipment(self, equipment_id: str) -> None:
        """
        DEPRECATED: Legacy method for backward compatibility. Use hard_delete_equipment() instead.
        Permanently delete an equipment from the database.
        """
        success = self._domain_equipment_service.permanently_delete_equipment(equipment_id)

        if not success:
            raise ValueError(
                f"Equipment with id {equipment_id} not found or could not be permanently deleted"
            )

    def export_equipments_by_job_id(self, job_id: str) -> ApplicationEquipmentExportResponseDto:
        """Export all equipments for a specific job"""
        # Get equipments from domain service
        equipments = self._domain_equipment_service.export_equipments_by_job_id(job_id)

        # Convert to application DTOs
        equipment_dtos = []
        for equipment in equipments:
            dto = EquipmentMapper.to_application_equipment_response_dto(equipment)
            equipment_dtos.append(dto)

        # Create export response
        return ApplicationEquipmentExportResponseDto(
            job_id=job_id,
            total_count=len(equipment_dtos),
            equipments=equipment_dtos,
            exported_at=datetime.now()
        )
