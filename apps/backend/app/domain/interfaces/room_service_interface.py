from typing import List

from app.domain.models.room_models import (
    DomainRoomCreateModel,
    DomainRoomResponseModel,
    DomainRoomUpdateModel,
)


class DomainRoomServiceInterface:
    def get_room(self, room_id: str) -> DomainRoomResponseModel:
        """Get a single room by ID"""
        pass

    def get_rooms(self) -> List[DomainRoomResponseModel]:
        """Get all rooms"""
        pass

    def create_room(self, room: DomainRoomCreateModel) -> DomainRoomResponseModel:
        """Create a new room"""
        pass

    def update_room(
        self, room_id: str, room: DomainRoomUpdateModel
    ) -> DomainRoomResponseModel:
        """Update an existing room"""
        pass

    def delete_room(self, room_id: str) -> None:
        """Delete a room"""
        pass

    def export_rooms_by_job_id(self, job_id: str) -> List[DomainRoomResponseModel]:
        """
        Export all rooms for a specific job

        Args:
            job_id: The ID of the job to export rooms for

        Returns:
            List of all rooms for the job
        """
        pass
