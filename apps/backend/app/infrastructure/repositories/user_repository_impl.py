from datetime import datetime, timezone
from typing import List, Optional, Tuple
from uuid import UUID, uuid4

from sqlalchemy.orm import Session, joinedload

from app.db.models.job import Job
from app.db.models.user import User
from app.domain.interfaces.user_repository_interface import UserRepositoryInterface
from app.domain.models.user_models import (
    DomainUserCreateModel,
    DomainUserResponseModel,
    DomainUserUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository
from app.shared.types.enums import UserRole


class UserRepositoryImpl(UserRepositoryInterface, BaseMySqlRepository):
    """Implementation of user repository using SQLAlchemy"""

    def __init__(self, db_session: Session):
        """
        Initialize with database session.

        Args:
            db_session: SQLAlchemy session (required)
        """
        if not db_session:
            raise ValueError("Database session is required")
        BaseMySqlRepository.__init__(self, db_session)

    def __del__(self):
        """Clean up database session if we own it."""
        # Note: Session cleanup is handled by the caller/dependency injection system
        pass

    def _to_domain_model(self, db_model: User, expand: bool = False) -> DomainUserResponseModel:
        """Convert DB model to domain model with optional job expansion"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            logger.info(f"🔄 DEBUG: Converting user {db_model.id} to domain model")

            # Get job IDs from relationship, excluding deleted jobs
            job_ids = [
                job.id for job in db_model.jobs if job.deleted_at is None
            ]
            logger.info(f"📋 DEBUG: Found {len(job_ids)} active jobs for user")

            # Get job details if expand is requested, excluding deleted jobs
            jobs = None
            if expand:
                from app.domain.models.user_models import JobDetail

                jobs = [
                    JobDetail(id=job.id, name=job.name)
                    for job in db_model.jobs
                    if job.deleted_at is None
                ]
                logger.info(f"📋 DEBUG: Expanded job details for {len(jobs)} jobs")

            domain_model = DomainUserResponseModel(
                id=db_model.id,
                first_name=db_model.first_name,
                last_name=db_model.last_name,
                email_address=db_model.email_address,
                password=db_model.password,
                role=db_model.role,
                job_ids=job_ids,
                jobs=jobs,  # Include job details when expanded
                created_at=db_model.created_at,
                updated_at=db_model.updated_at,
                deleted_at=db_model.deleted_at,
            )
            logger.info(f"✅ DEBUG: Successfully created domain model for user {db_model.id}")
            return domain_model

        except Exception as e:
            logger.error(f"💥 DEBUG: Error converting user {db_model.id} to domain model: {e}", exc_info=True)
            raise

    def get_by_email(self, email: str, expand: bool = False) -> Optional[DomainUserResponseModel]:
        """Get user by email and return domain model with optional expansion"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            logger.info(f"🔍 DEBUG: Looking for user with email: {email}")
            query = self.session.query(User).filter(User.email_address == email, User.deleted_at.is_(None))
            # Eagerly load the jobs relationship
            query = query.options(joinedload(User.jobs))
            user_record = query.first()

            if user_record is None:
                logger.warning(f"❌ DEBUG: No user found with email: {email}")
                return None

            logger.info(f"✅ DEBUG: Found user: {user_record.id}, email: {user_record.email_address}")
            logger.info(f"🔗 DEBUG: User has {len(user_record.jobs)} jobs associated")

            # Try to convert to domain model
            domain_model = self._to_domain_model(user_record, expand)
            logger.info("✅ DEBUG: Successfully converted to domain model")
            return domain_model

        except Exception as e:
            logger.error(f"💥 DEBUG: Error fetching user by email {email}: {e}", exc_info=True)
            return None

    def get_users(
        self, limit: int, offset: int, search: Optional[str] = None,
        sortBy: Optional[List[str]] = None, deleted: bool = False, expand: bool = False,
        roles: Optional[List[str]] = None
    ) -> Tuple[List[DomainUserResponseModel], int]:
        """Get users with pagination and optional expansion of job details"""
        try:
            # Build query
            query = self.session.query(User)

            # Exclude admin users from the results
            query = query.filter(User.role != UserRole.ADMINISTRATOR)

            # Apply role filtering if provided
            if roles:
                # Convert string roles to UserRole enums for filtering
                valid_roles = []
                for role_str in roles:
                    try:
                        valid_roles.append(UserRole(role_str))
                    except ValueError:
                        # Skip invalid role strings
                        continue
                if valid_roles:
                    query = query.filter(User.role.in_(valid_roles))

            # Handle deleted filter
            if not deleted:
                query = query.filter(User.deleted_at.is_(None))

            # Apply search filter if provided
            if search:
                # Search in first_name, last_name, or email_address
                search_pattern = f"%{search}%"
                query = query.filter(
                    (User.first_name.ilike(search_pattern)) |
                    (User.last_name.ilike(search_pattern)) |
                    (User.email_address.ilike(search_pattern))
                )

            # Get total count for pagination
            total_count = query.count()

            # Apply sorting
            if sortBy:
                # Since we now only pass one sort item at a time, simplify the logic
                sort_item = sortBy[0]  # Get the single sort item
                column_name, *direction = sort_item.split(":")
                sort_direction = direction[0] if direction else "asc"

                if hasattr(User, column_name):
                    column = getattr(User, column_name)
                    if sort_direction == "desc":
                        query = query.order_by(column.desc())
                    else:
                        query = query.order_by(column.asc())
            else:
                # Default sort: created_at desc if no sort specified
                query = query.order_by(User.created_at.desc())

            # Eagerly load the jobs relationship to ensure IDs are populated
            query = query.options(joinedload(User.jobs))

            # Apply pagination
            rows = query.offset(offset).limit(limit).all()

            # Convert to domain models with expand option
            users = [self._to_domain_model(user, expand) for user in rows]
            return users, total_count
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching users: {e}", exc_info=True)
            return [], 0

    def get_user(self, user_id: UUID, include_deleted: bool = False, expand: bool = False) -> Optional[DomainUserResponseModel]:
        """Get user by ID and return domain model with optional expansion"""
        try:
            # Build query
            query = self.session.query(User).filter(User.id == user_id)

            # Only filter out deleted users if include_deleted is False
            if not include_deleted:
                query = query.filter(User.deleted_at.is_(None))

            # Eagerly load the jobs relationship
            query = query.options(joinedload(User.jobs))

            row = query.first()
            if row is None:
                return None
            return self._to_domain_model(row, expand)
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error fetching user by ID: {e}", exc_info=True)
            return None

    def create_user(
        self, user_data: DomainUserCreateModel
    ) -> DomainUserResponseModel:
        """Create a new user"""
        try:
            # Check if user already exists
            existing_user = self.get_by_email(user_data.email_address)
            if existing_user:
                raise ValueError("A user with this email already exists.")

            # Check if all jobs exist if job_ids are provided
            if user_data.job_ids:
                for job_id in user_data.job_ids:
                    job = self.session.query(Job).filter(Job.id == job_id).first()
                    if not job:
                        raise ValueError(f"Job with ID {job_id} does not exist.")

            # Create the user
            user = User(
                id=str(uuid4()),
                first_name=user_data.first_name,
                last_name=user_data.last_name,
                email_address=user_data.email_address,
                password=user_data.password,
                role=user_data.role,
                created_at=datetime.now(timezone.utc),
                updated_at=datetime.now(timezone.utc),
                deleted_at=None,
            )

            # Add the user to the session first so it gets an ID
            self.session.add(user)
            self.session.flush()

            # Add jobs to the user if provided
            if user_data.job_ids:
                jobs = self.session.query(Job).filter(Job.id.in_(user_data.job_ids)).all()
                user.jobs = jobs

            # Commit all changes
            self.session.commit()
            self.session.refresh(user)

            return self._to_domain_model(user)
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error creating user: {e}", exc_info=True)
            raise

    def update_user(
        self, user_id: str, user_data: DomainUserUpdateModel
    ) -> DomainUserResponseModel:
        """Update user from domain model and return domain model"""
        try:
            user = self.session.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
            if user is None:
                raise ValueError("User not found.")

            # Only update fields that are provided
            if user_data.first_name is not None:
                user.first_name = user_data.first_name
            if user_data.last_name is not None:
                user.last_name = user_data.last_name
            if user_data.email_address is not None:
                user.email_address = user_data.email_address
            if user_data.password is not None:
                user.password = user_data.password
            if user_data.role is not None:
                user.role = user_data.role

            # Update jobs if provided
            if user_data.job_ids is not None:
                # Check if all jobs exist
                for job_id in user_data.job_ids:
                    job = self.session.query(Job).filter(Job.id == job_id).first()
                    if not job:
                        raise ValueError(f"Job with ID {job_id} does not exist.")

                # Update user's jobs
                jobs = self.session.query(Job).filter(Job.id.in_(user_data.job_ids)).all()
                user.jobs = jobs

            user.updated_at = datetime.now(timezone.utc)

            self.session.commit()
            self.session.refresh(user)

            return self._to_domain_model(user)
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error updating user: {e}", exc_info=True)
            raise

    def delete_user(self, user_id: str) -> None:
        """Hard delete user"""
        try:
            user = self.session.query(User).filter(User.id == user_id).first()
            if user is None:
                raise ValueError("User not found.")

            # Clear any job associations first to avoid foreign key constraint issues
            if hasattr(user, 'jobs'):
                user.jobs = []
            self.session.flush()

            # Delete the user
            self.session.delete(user)
            self.session.commit()
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error deleting user: {e}", exc_info=True)
            raise

    def soft_delete_user(self, user_id: str) -> bool:
        """
        Soft delete a user by setting its deleted_at timestamp.

        Args:
            user_id: ID of the user to soft delete

        Returns:
            True if soft deletion was successful, False if user not found

        Raises:
            Exception: Database errors (after rollback)
        """
        try:
            user = self.session.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()

            if not user:
                return False

            # Soft delete by setting deleted_at timestamp
            user.deleted_at = datetime.now(timezone.utc)

            # Make sure to commit the changes
            self.session.commit()

            return True
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error soft deleting user: {e}", exc_info=True)
            raise

    def update_password(self, user_id: UUID, new_password_hashed: str) -> DomainUserResponseModel:
        """Update password and return domain model"""
        try:
            user = self.session.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
            if user is None:
                raise ValueError("User not found")

            user.password = new_password_hashed
            user.updated_at = datetime.now(timezone.utc)
            self.session.commit()
            self.session.refresh(user)

            return self._to_domain_model(user)
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error updating password: {e}", exc_info=True)
            raise

    def update_user_role(self, user_id: str, new_role: UserRole) -> None:
        """Update a user's role."""
        try:
            user = self.session.query(User).filter(User.id == user_id, User.deleted_at.is_(None)).first()
            if user is None:
                raise ValueError(f"User with ID {user_id} not found")

            user.role = new_role
            user.updated_at = datetime.now(timezone.utc)
            self.session.commit()
            self.session.refresh(user)
        except Exception as e:
            self.session.rollback()
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error updating user role: {e}", exc_info=True)
            raise
