from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.models.job_models import (
    DomainJobCreateModel,
    DomainJobResponseModel,
    DomainJobUpdateModel,
)
from app.domain.models.job_user_models import DomainJobUserModel
from app.shared.types.enums import JobUserType


class JobRepositoryInterface(ABC):
    """Interface for job repository implementations."""

    @abstractmethod
    def get_job(self, job_id: str) -> Optional[DomainJobResponseModel]:
        """Get a job by its ID."""
        pass

    @abstractmethod
    def get_jobs(
        self,
        limit: Optional[int] = None,
        offset: Optional[int] = None
    ) -> List[DomainJobResponseModel]:
        """Get jobs with optional pagination parameters."""
        pass

    @abstractmethod
    def get_jobs_count(self) -> int:
        """Get total count of non-deleted jobs."""
        pass

    @abstractmethod
    def create_job(
        self, job: DomainJobCreateModel, user_id: str
    ) -> DomainJobResponseModel:
        """Create a new job."""
        pass

    @abstractmethod
    def update_job(
        self, job_id: str, job: DomainJobUpdateModel
    ) -> DomainJobResponseModel:
        """Update an existing job."""
        pass

    @abstractmethod
    def soft_delete_job(self, job_id: str) -> None:
        """Soft delete a job by setting deleted_at."""
        pass

    @abstractmethod
    def delete_job(self, job_id: str) -> None:
        """Hard delete a job from the database."""
        pass

    @abstractmethod
    def add_user_to_job(self, job_id: str, user_id: str, user_type: JobUserType) -> None:
        """
        Add a user to a job with specific type.

        Args:
            job_id: Job ID
            user_id: User ID
            user_type: Job-User relation type (PJC/JOB_PJC/STAFF)
        """
        pass

    @abstractmethod
    def remove_user_from_job(self, job_id: str, user_id: str) -> None:
        """
        Remove a user from a job.

        Args:
            job_id: Job ID
            user_id: User ID
        """
        pass

    @abstractmethod
    def get_job_users(self, job_id: str) -> List[DomainJobUserModel]:
        """
        Get all users associated with a job.

        Args:
            job_id: Job ID

        Returns:
            List of job-user relations with type
        """
        pass

    @abstractmethod
    def update_job_user_type(self, job_id: str, user_id: str, user_type: JobUserType) -> None:
        """
        Update the type of a user in a job.

        Args:
            job_id: Job ID
            user_id: User ID
            user_type: New job-user relation type
        """
        pass

    @abstractmethod
    def get_user_job_relation_type(self, job_id: str, user_id: str) -> Optional[JobUserType]:
        """
        Get the relation type of a user for a specific job.

        Args:
            job_id: Job ID
            user_id: User ID

        Returns:
            JobUserType if relation exists, None otherwise
        """
        pass

    @abstractmethod
    def add_building_to_job(self, job_id: str, building_id: str) -> None:
        """
        Add a building to a job.

        Args:
            job_id: Job ID
            building_id: Building ID

        Raises:
            ValueError: If job or building not found, or if relation already exists
        """
        pass

    @abstractmethod
    def remove_building_from_job(self, job_id: str, building_id: str) -> None:
        """
        Remove a building from a job.

        Args:
            job_id: Job ID
            building_id: Building ID

        Raises:
            ValueError: If relation not found
        """
        pass

    @abstractmethod
    def get_job_buildings(self, job_id: str) -> List[str]:
        """
        Get all building IDs associated with a job.

        Args:
            job_id: Job ID

        Returns:
            List of building IDs
        """
        pass

    @abstractmethod
    def assign_pjc_with_role_update(self, job_id: str, new_pjc_user_id: str) -> None:
        """
        Assign a new PJC user to a job with role management.

        Business logic:
        1. Find all current PJC users for this job
        2. For each current PJC user:
           - Demote User.role from MANAGER to EDITOR
           - Remove job-user relation
        3. For the new PJC user:
           - Promote User.role to MANAGER
           - Create PJC relation to the job

        Args:
            job_id: Job ID
            new_pjc_user_id: ID of the new PJC user

        Raises:
            ValueError: If job or user not found, or if user is deleted
        """
        pass
