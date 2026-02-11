from datetime import datetime
from typing import List, Optional
from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.db.models.generation import Generation
from app.domain.models.generation_models import (
    DomainGenerationCreateModel,
    DomainGenerationFilterModel,
    DomainGenerationResponseModel,
    DomainGenerationUpdateModel,
)


class GenerationRepositoryImpl:
    def __init__(self, db: Session):
        self._db = db

    def get_generations(
        self, filter_params: Optional[DomainGenerationFilterModel] = None
    ) -> List[DomainGenerationResponseModel]:
        """Get all generations with optional filtering"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            query = self._db.query(Generation)

            # Apply filters if provided
            if filter_params:
                # Remove name filtering since Generation model doesn't have a name field
                if filter_params.job_id:
                    # Normalize job_id by removing dashes and converting to string
                    normalized_job_id = str(filter_params.job_id).replace('-', '')
                    logger.info(f"Filtering generations by job_id: {normalized_job_id}")

                    # Use OR condition to match with or without dashes
                    from sqlalchemy import or_
                    query = query.filter(
                        or_(
                            Generation.job_id == filter_params.job_id,  # Original format
                            Generation.job_id == normalized_job_id,     # Without dashes
                            # Also try with UUID standard format (with dashes)
                            Generation.job_id == str(UUID(normalized_job_id)) if len(normalized_job_id) == 32 else None
                        )
                    )

            rows = query.all()

            # Log the results for debugging
            logger.info(f"Found {len(rows)} generations matching the filter criteria")

            if not rows:
                return []

            generations = [
                DomainGenerationResponseModel(
                    id=str(row.id),  # Always convert to string for consistency
                    job_id=str(row.job_id),  # Always convert to string for consistency
                    launched_at=row.launched_at,
                    batch_1_status=row.batch_1_status,
                    batch_1_updated_at=row.batch_1_updated_at,
                    batch_2_status=row.batch_2_status,
                    batch_2_updated_at=row.batch_2_updated_at,
                    batch_3_status=row.batch_3_status,
                    batch_3_updated_at=row.batch_3_updated_at,
                    batch_4_status=row.batch_4_status,
                    batch_4_updated_at=row.batch_4_updated_at,
                    batch_5_status=row.batch_5_status,
                    batch_5_updated_at=row.batch_5_updated_at,
                    created_at=row.created_at,
                    updated_at=row.updated_at,
                    deleted_at=row.deleted_at,
                )
                for row in rows
            ]
            return generations
        except Exception as e:
            logger.error(f"Error in get_generations: {str(e)}", exc_info=True)
            return []

    def count_generations(
        self, filter_params: Optional[DomainGenerationFilterModel] = None
    ) -> int:
        """Count generations with optional filtering"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            query = self._db.query(Generation)

            # Apply filters if provided
            if filter_params:
                # Remove name filtering since Generation model doesn't have a name field
                if filter_params.job_id:
                    # Normalize job_id by removing dashes and converting to string
                    normalized_job_id = str(filter_params.job_id).replace('-', '')
                    logger.info(f"Counting generations by job_id: {normalized_job_id}")

                    # Use OR condition to match with or without dashes
                    from sqlalchemy import or_
                    query = query.filter(
                        or_(
                            Generation.job_id == filter_params.job_id,  # Original format
                            Generation.job_id == normalized_job_id,     # Without dashes
                            # Also try with UUID standard format (with dashes)
                            Generation.job_id == str(UUID(normalized_job_id)) if len(normalized_job_id) == 32 else None
                        )
                    )

            count = query.count()
            logger.info(f"Count result: {count} generations")
            return count
        except Exception as e:
            logger.error(f"Error in count_generations: {str(e)}", exc_info=True)
            return 0

    def get_generation(self, id: UUID) -> Optional[DomainGenerationResponseModel]:
        """Get a generation by ID"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Convert input ID to string for consistent comparison
            id_str = str(id)
            logger.info(f"Looking for generation with ID: {id_str}")

            # Try additional direct debug queries to inspect the data
            all_generations = self._db.query(Generation.id).all()
            generation_ids = [str(g.id) for g in all_generations]
            logger.info(f"All generation IDs in database: {generation_ids}")

            # Check if the ID exists in any format
            id_no_dashes = id_str.replace('-', '')
            exists_with_dashes = id_str in generation_ids
            exists_without_dashes = id_no_dashes in generation_ids

            if exists_with_dashes:
                logger.info(f"Found generation with dashed ID format: {id_str}")
            elif exists_without_dashes:
                logger.info(f"Found generation with no-dash ID format: {id_no_dashes}")
            else:
                logger.warning(f"Generation ID not found in any format. Requested: {id_str}")

            # Use OR condition to match with both formats
            from sqlalchemy import or_

            query = self._db.query(Generation).filter(
                or_(
                    Generation.id == id_str,       # Original format with dashes
                    Generation.id == id_no_dashes  # Without dashes
                )
            )

            try:
                # Try to get the generation directly using the ID format from the database
                for gen_id in generation_ids:
                    if gen_id.replace('-', '') == id_no_dashes:
                        direct_query = self._db.query(Generation).filter(Generation.id == gen_id)
                        direct_result = direct_query.first()
                        if direct_result:
                            logger.info(f"Found generation using direct ID match: {gen_id}")
                            row = direct_result
                            break
                else:
                    # If no direct match found, use the original query
                    row = query.first()
            except Exception as query_error:
                logger.error(f"Error in direct query: {str(query_error)}", exc_info=True)
                # Fall back to original query
                row = query.first()

            if row is None:
                logger.warning(f"Generation not found with ID: {id_str}")
                raise ValueError(f"Generation not found with ID: {id_str}")

            logger.info(f"Found generation: {row.id}, job_id: {row.job_id}")

            return DomainGenerationResponseModel(
                id=str(row.id),  # Always convert to string for consistency
                job_id=str(row.job_id),  # Always convert to string for consistency
                launched_at=row.launched_at,
                batch_1_status=row.batch_1_status,
                batch_1_updated_at=row.batch_1_updated_at,
                batch_2_status=row.batch_2_status,
                batch_2_updated_at=row.batch_2_updated_at,
                batch_3_status=row.batch_3_status,
                batch_3_updated_at=row.batch_3_updated_at,
                batch_4_status=row.batch_4_status,
                batch_4_updated_at=row.batch_4_updated_at,
                batch_5_status=row.batch_5_status,
                batch_5_updated_at=row.batch_5_updated_at,
                created_at=row.created_at,
                updated_at=row.updated_at,
                deleted_at=row.deleted_at,
            )
        except Exception as e:
            logger.error(f"Error in get_generation: {str(e)}", exc_info=True)
            raise ValueError(f"Generation not found: {str(e)}")

    def get_generation_by_job_id(self, job_id: UUID) -> Optional[DomainGenerationResponseModel]:
        """Get the latest generation by job ID"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Convert job_id to string for consistent comparison
            job_id_str = str(job_id)
            logger.info(f"Looking for latest generation by job ID: {job_id_str}")

            # Query the database for the LATEST generation by job ID (ordered by created_at desc)
            row = (
                self._db.query(Generation)
                .filter(Generation.job_id == job_id_str)
                .order_by(Generation.created_at.desc())
                .first()
            )

            if row is None:
                logger.info(f"No generation found for job_id: {job_id_str}")
                return None

            logger.info(f"Found latest generation: {row.id}, {row.job_id}, created_at: {row.created_at}")

            # TEMPORARY WORKAROUND: Map "START" to "TRIGGERED" for BatchStatus enum compatibility
            # TODO: Remove this workaround after infrastructure team fixes Step Functions to use "triggered" instead of "start"
            # Related: Terraform step_functions/main.tf needs to change type="start" to type="triggered"
            def normalize_batch_status(status):
                """Temporary workaround to map START to TRIGGERED"""
                if isinstance(status, str) and status.upper() == "START":
                    return "TRIGGERED"
                return status

            return DomainGenerationResponseModel(
                id=str(row.id),
                job_id=str(row.job_id),
                launched_at=row.launched_at,
                batch_1_status=normalize_batch_status(row.batch_1_status),
                batch_1_updated_at=row.batch_1_updated_at,
                batch_2_status=normalize_batch_status(row.batch_2_status),
                batch_2_updated_at=row.batch_2_updated_at,
                batch_3_status=normalize_batch_status(row.batch_3_status),
                batch_3_updated_at=row.batch_3_updated_at,
                batch_4_status=normalize_batch_status(row.batch_4_status),
                batch_4_updated_at=row.batch_4_updated_at,
                batch_5_status=normalize_batch_status(row.batch_5_status),
                batch_5_updated_at=row.batch_5_updated_at,
                created_at=row.created_at,
                updated_at=row.updated_at,
                deleted_at=row.deleted_at,
            )
        except Exception as e:
            logger.error(f"Error in get_generation_by_job_id: {str(e)}", exc_info=True)
            raise ValueError(f"Error getting generation by job ID: {str(e)}")

    def get_generations_by_job_ids(self, job_ids: List[str]) -> dict[str, Optional[DomainGenerationResponseModel]]:
        """Batch fetch generations by multiple job IDs"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            if not job_ids:
                return {}

            logger.info(f"Batch fetching generations for {len(job_ids)} job IDs")

            # Query the database for generations by job IDs
            rows = self._db.query(Generation).filter(Generation.job_id.in_(job_ids)).order_by(Generation.created_at.asc()).all()

            # Create a mapping of job_id to generation
            result = {}
            for job_id in job_ids:
                result[job_id] = None  # Initialize with None

            # TEMPORARY WORKAROUND: Map "START" to "TRIGGERED" for BatchStatus enum compatibility
            # TODO: Remove this workaround after infrastructure team fixes Step Functions to use "triggered" instead of "start"
            # Related: Terraform step_functions/main.tf needs to change type="start" to type="triggered"
            def normalize_batch_status(status):
                """Temporary workaround to map START to TRIGGERED"""
                if isinstance(status, str) and status.upper() == "START":
                    return "TRIGGERED"
                return status

            # Fill in the found generations
            for row in rows:
                result[row.job_id] = DomainGenerationResponseModel(
                    id=str(row.id),
                    job_id=str(row.job_id),
                    launched_at=row.launched_at,
                    batch_1_status=normalize_batch_status(row.batch_1_status),
                    batch_1_updated_at=row.batch_1_updated_at,
                    batch_2_status=normalize_batch_status(row.batch_2_status),
                    batch_2_updated_at=row.batch_2_updated_at,
                    batch_3_status=normalize_batch_status(row.batch_3_status),
                    batch_3_updated_at=row.batch_3_updated_at,
                    batch_4_status=normalize_batch_status(row.batch_4_status),
                    batch_4_updated_at=row.batch_4_updated_at,
                    batch_5_status=normalize_batch_status(row.batch_5_status),
                    batch_5_updated_at=row.batch_5_updated_at,
                    created_at=row.created_at,
                    updated_at=row.updated_at,
                    deleted_at=row.deleted_at,
                )

            logger.info(f"Found {len(rows)} generations out of {len(job_ids)} job IDs")
            return result

        except Exception as e:
            logger.error(f"Error in get_generations_by_job_ids: {str(e)}", exc_info=True)
            return {job_id: None for job_id in job_ids}

    def create_generation(
        self, payload: DomainGenerationCreateModel
    ) -> DomainGenerationResponseModel:
        """Create a new generation"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Create new UUID as string
            new_id = str(uuid4())

            # Create a record in the database
            logger.info(f"Creating generation for job_id: {payload.job_id}")

            row = Generation(
                id=new_id,
                job_id=payload.job_id,  # Store job_id as is - can be validated for existence elsewhere
                created_at=datetime.now(),
                updated_at=datetime.now(),
            )
            self._db.add(row)
            self._db.commit()
            self._db.refresh(row)

            logger.info(f"Created generation with ID: {row.id}")

            return DomainGenerationResponseModel(
                id=str(row.id),  # Always convert to string for consistency
                job_id=str(row.job_id),  # Always convert to string for consistency
                launched_at=row.launched_at,
                batch_1_status=row.batch_1_status,
                batch_1_updated_at=row.batch_1_updated_at,
                batch_2_status=row.batch_2_status,
                batch_2_updated_at=row.batch_2_updated_at,
                batch_3_status=row.batch_3_status,
                batch_3_updated_at=row.batch_3_updated_at,
                batch_4_status=row.batch_4_status,
                batch_4_updated_at=row.batch_4_updated_at,
                batch_5_status=row.batch_5_status,
                batch_5_updated_at=row.batch_5_updated_at,
                created_at=row.created_at,
                updated_at=row.updated_at,
                deleted_at=row.deleted_at,
            )
        except Exception as e:
            self._db.rollback()
            logger.error(f"Error creating generation: {e}", exc_info=True)
            raise ValueError(f"Error creating generation: {str(e)}")

    def update_generation(
        self, id: UUID, payload: DomainGenerationUpdateModel
    ) -> DomainGenerationResponseModel:
        """Update an existing generation"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Convert input ID to string for consistent comparison
            id_str = str(id)
            logger.info(f"Updating generation with ID: {id_str}")

            # Normalize ID by removing dashes
            id_no_dashes = id_str.replace('-', '')

            # Use OR condition to match with both formats
            from sqlalchemy import or_

            query = self._db.query(Generation).filter(
                or_(
                    Generation.id == id_str,       # Original format with dashes
                    Generation.id == id_no_dashes  # Without dashes
                )
            )

            row = query.first()

            if not row:
                logger.warning(f"Generation not found with ID: {id_str}")
                raise ValueError(f"Generation not found with ID: {id_str}")

            logger.info(f"Found generation to update: {row.id}, job_id: {row.job_id}")

            # Update fields (remove name field update since it doesn't exist)
            if payload.job_id is not None:
                row.job_id = payload.job_id

            row.updated_at = datetime.now()

            self._db.commit()
            self._db.refresh(row)

            logger.info(f"Updated generation: {row.id}, job_id: {row.job_id}")

            return DomainGenerationResponseModel(
                id=str(row.id),
                job_id=str(row.job_id),
                launched_at=row.launched_at,
                batch_1_status=row.batch_1_status,
                batch_1_updated_at=row.batch_1_updated_at,
                batch_2_status=row.batch_2_status,
                batch_2_updated_at=row.batch_2_updated_at,
                batch_3_status=row.batch_3_status,
                batch_3_updated_at=row.batch_3_updated_at,
                batch_4_status=row.batch_4_status,
                batch_4_updated_at=row.batch_4_updated_at,
                batch_5_status=row.batch_5_status,
                batch_5_updated_at=row.batch_5_updated_at,
                created_at=row.created_at,
                updated_at=row.updated_at,
                deleted_at=row.deleted_at,
            )
        except Exception as e:
            self._db.rollback()
            logger.error(f"Error in update_generation: {str(e)}", exc_info=True)
            raise ValueError(f"Error updating generation: {str(e)}")

    def delete_generation(self, id: str) -> None:
        """Soft delete a generation by ID"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            # Convert input ID to string for consistent comparison
            id_str = str(id)
            logger.info(f"Soft-deleting generation with ID: {id_str}")

            # Normalize ID by removing dashes
            id_no_dashes = id_str.replace('-', '')

            # Use OR condition to match with both formats
            from sqlalchemy import or_

            query = self._db.query(Generation).filter(
                or_(
                    Generation.id == id_str,       # Original format with dashes
                    Generation.id == id_no_dashes  # Without dashes
                )
            )

            row = query.first()

            if row is None:
                logger.warning(f"Generation not found with ID: {id_str}")
                raise ValueError(f"Generation not found with ID: {id_str}")

            logger.info(f"Found generation to soft-delete: {row.id}, job_id: {row.job_id}")

            # Instead of hard delete, set deleted_at timestamp
            row.deleted_at = datetime.now()
            self._db.commit()

            logger.info(f"Soft-deleted generation: {id_str}")
        except Exception as e:
            self._db.rollback()
            logger.error(f"Error in delete_generation: {str(e)}", exc_info=True)

            # Check if it's a foreign key constraint issue
            if "foreign key constraint fails" in str(e):
                logger.error("Foreign key constraint error: generation is referenced by other entities")
                raise ValueError("Cannot delete generation because it is referenced by other entities (drawings, floors, etc.)")
            else:
                raise ValueError(f"Error deleting generation: {str(e)}")

    def soft_delete_generation(self, id: str) -> None:
        """
        Soft delete a generation by setting its deleted_at timestamp.

        This is functionally identical to delete_generation since it already performs a soft delete.

        Args:
            id: ID of the generation to soft delete

        Raises:
            ValueError: If generation not found or constraint violation occurs
        """
        return self.delete_generation(id)

    def get_generations_paginated(
        self,
        filter_params: Optional[DomainGenerationFilterModel] = None,
        page: int = 1,
        count_per_page: int = 10
    ) -> List[DomainGenerationResponseModel]:
        """Get paginated generations with optional filtering using database-level pagination"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            query = self._db.query(Generation)

            # Apply filters if provided
            if filter_params:
                # Remove name filtering since Generation model doesn't have a name field
                if filter_params.job_id:
                    # Normalize job_id by removing dashes and converting to string
                    normalized_job_id = str(filter_params.job_id).replace('-', '')
                    logger.info(f"Filtering generations by job_id: {normalized_job_id}")

                    # Use OR condition to match with or without dashes
                    from sqlalchemy import or_
                    query = query.filter(
                        or_(
                            Generation.job_id == filter_params.job_id,  # Original format
                            Generation.job_id == normalized_job_id,     # Without dashes
                            # Also try with UUID standard format (with dashes)
                            Generation.job_id == str(UUID(normalized_job_id)) if len(normalized_job_id) == 32 else None
                        )
                    )

            # Apply database-level pagination
            offset = (page - 1) * count_per_page
            rows = query.offset(offset).limit(count_per_page).all()

            # Log the results for debugging
            logger.info(f"Found {len(rows)} generations on page {page} with limit {count_per_page}")

            if not rows:
                return []

            generations = [
                DomainGenerationResponseModel(
                    id=str(row.id),  # Always convert to string for consistency
                    job_id=str(row.job_id),  # Always convert to string for consistency
                    launched_at=row.launched_at,
                    batch_1_status=row.batch_1_status,
                    batch_1_updated_at=row.batch_1_updated_at,
                    batch_2_status=row.batch_2_status,
                    batch_2_updated_at=row.batch_2_updated_at,
                    batch_3_status=row.batch_3_status,
                    batch_3_updated_at=row.batch_3_updated_at,
                    batch_4_status=row.batch_4_status,
                    batch_4_updated_at=row.batch_4_updated_at,
                    batch_5_status=row.batch_5_status,
                    batch_5_updated_at=row.batch_5_updated_at,
                    created_at=row.created_at,
                    updated_at=row.updated_at,
                    deleted_at=row.deleted_at,
                )
                for row in rows
            ]
            return generations
        except Exception as e:
            logger.error(f"Error in get_generations_paginated: {str(e)}", exc_info=True)
            return []

    def get_generations_by_ids(self, generation_ids: List[str]) -> List[DomainGenerationResponseModel]:
        """Batch fetch generations by IDs to prevent N+1 queries"""
        import logging
        logger = logging.getLogger(__name__)

        try:
            if not generation_ids:
                return []

            # Use IN clause for efficient batch fetching
            rows = self._db.query(Generation).filter(Generation.id.in_(generation_ids)).all()

            logger.info(f"Batch fetched {len(rows)} generations for {len(generation_ids)} requested IDs")

            generations = [
                DomainGenerationResponseModel(
                    id=str(row.id),
                    job_id=str(row.job_id),
                    launched_at=row.launched_at,
                    batch_1_status=row.batch_1_status,
                    batch_1_updated_at=row.batch_1_updated_at,
                    batch_2_status=row.batch_2_status,
                    batch_2_updated_at=row.batch_2_updated_at,
                    batch_3_status=row.batch_3_status,
                    batch_3_updated_at=row.batch_3_updated_at,
                    batch_4_status=row.batch_4_status,
                    batch_4_updated_at=row.batch_4_updated_at,
                    batch_5_status=row.batch_5_status,
                    batch_5_updated_at=row.batch_5_updated_at,
                    created_at=row.created_at,
                    updated_at=row.updated_at,
                    deleted_at=row.deleted_at,
                )
                for row in rows
            ]
            return generations
        except Exception as e:
            logger.error(f"Error in get_generations_by_ids: {str(e)}", exc_info=True)
            return []
