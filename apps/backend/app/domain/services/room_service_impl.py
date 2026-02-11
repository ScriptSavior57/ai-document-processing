"""Room service implementation in the domain layer."""

import logging
from typing import List

from app.domain.interfaces.room_service_interface import DomainRoomServiceInterface
from app.domain.models.room_models import (
    DomainRoomCreateModel,
    DomainRoomResponseModel,
    DomainRoomUpdateModel,
)
from app.infrastructure.repositories.room_repository_impl import RoomRepositoryImpl

logger = logging.getLogger(__name__)


class DomainRoomServiceImpl(DomainRoomServiceInterface):
    """Implementation of the room service in the domain layer."""

    def __init__(self, room_repository: RoomRepositoryImpl):
        self._repository = room_repository

    def get_rooms(self) -> List[DomainRoomResponseModel]:
        rooms = self._repository.get_rooms()
        if rooms is None:
            raise ValueError("Rooms not found")
        return rooms

    def get_room(self, room_id: str) -> DomainRoomResponseModel:
        room = self._repository.get_room(room_id)
        if room is None:
            raise ValueError("Room not found")
        return room

    def create_room(
        self, payload: DomainRoomCreateModel
    ) -> DomainRoomResponseModel:
        return self._repository.create_room(payload)

    def update_room(
        self, room_id: str, payload: DomainRoomUpdateModel
    ) -> DomainRoomResponseModel:
        return self._repository.update_room(room_id, payload)

    def delete_room(self, room_id: str) -> None:
        self._repository.delete_room(room_id)

    def soft_delete_room(self, room_id: str) -> None:
        """
        Soft delete a room by setting its deleted_at timestamp.

        Args:
            room_id: ID of the room to soft delete

        Raises:
            ValueError: If room not found
        """
        try:
            self._repository.soft_delete_room(room_id)
        except Exception as e:
            # Log the error
            logger.error(f"Error soft deleting room: {str(e)}")

            # Check if this is a not found error
            if "not found" in str(e).lower():
                raise ValueError(f"Room with ID {room_id} not found")

            # Re-raise the exception for other errors
            raise

    def export_rooms_by_job_id(self, job_id: str) -> List[DomainRoomResponseModel]:
        """Export all rooms for a specific job"""
        from app.domain.models.room_models import DomainRoomFilterModel

        # Create filter with job_id
        filter_params = DomainRoomFilterModel(job_id=job_id)

        # Use the existing get_rooms_paginated method with job_id filter
        # Set a high count_per_page to get all rooms for the job
        rooms, _ = self._repository.get_rooms_paginated(
            page=1,
            count_per_page=10000,  # Large number to get all rooms
            filter_params=filter_params
        )
        return rooms
