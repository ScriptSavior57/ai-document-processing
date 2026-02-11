import logging
from datetime import datetime
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session, joinedload

from app.db.models.equipment import Equipment
from app.db.models.equipment_figure import EquipmentFigure
from app.db.models.table_figure import TableFigure
from app.domain.interfaces.equipment_figure_repository_interface import (
    EquipmentFigureRepositoryInterface,
)
from app.domain.models.equipment_figure_models import (
    DomainEquipmentFigureCreateModel,
    DomainEquipmentFigureExpandedModel,
    DomainEquipmentFigureFilterModel,
    DomainEquipmentFigureResponseModel,
    DomainEquipmentFigureUpdateModel,
)

logger = logging.getLogger(__name__)


class EquipmentFigureRepositoryImpl(EquipmentFigureRepositoryInterface):
    """Implementation of equipment figure relation repository"""

    def __init__(self, db_session: Session):
        self.db = db_session

    def get_by_id(self, equipment_figure_id: str, expand: bool = False) -> Optional[DomainEquipmentFigureResponseModel]:
        """Get an equipment figure relation by ID"""
        try:
            query = self.db.query(EquipmentFigure)

            if expand:
                query = query.options(
                    joinedload(EquipmentFigure.equipment),
                    joinedload(EquipmentFigure.table_figure)
                )

            relation = query.filter(EquipmentFigure.id == equipment_figure_id).first()

            if not relation:
                return None

            if expand:
                return DomainEquipmentFigureExpandedModel(
                    id=relation.id,
                    equipment_id=relation.equipment_id,
                    table_figure_id=relation.table_figure_id,
                    background_image_size=relation.background_image_size,
                    background_image_path=relation.background_image_path,
                    points_pt=relation.points_pt,  # Field name matches database model
                    bbox_relative=None,  # Deprecated - using points_pt instead
                    equipment=self._equipment_to_dto(relation.equipment) if hasattr(relation, 'equipment') and relation.equipment else None,
                    table_figure=self._table_figure_to_dto(relation.table_figure) if hasattr(relation, 'table_figure') and relation.table_figure else None,
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    deleted_at=None,
                )
            else:
                return DomainEquipmentFigureResponseModel(
                    id=relation.id,
                    equipment_id=relation.equipment_id,
                    table_figure_id=relation.table_figure_id,
                    background_image_size=relation.background_image_size,
                    background_image_path=relation.background_image_path,
                    points_pt=relation.points_pt,  # Field name matches database model
                    bbox_relative=None,  # Deprecated - using points_pt instead
                    created_at=datetime.now(),
                    updated_at=datetime.now(),
                    deleted_at=None,
                )

        except Exception as e:
            logger.error(f"Error getting equipment figure relation by ID {equipment_figure_id}: {str(e)}")
            raise e

    def get_paginated(
        self,
        page: int,
        count_per_page: int,
        filter_params: Optional[DomainEquipmentFigureFilterModel] = None,
        expand: bool = False,
        fetchAll: bool = False,
    ) -> Tuple[List[DomainEquipmentFigureResponseModel], int]:
        """Get equipment figure relations with pagination and optional filtering"""
        try:
            query = self.db.query(EquipmentFigure)

            if expand:
                query = query.options(
                    joinedload(EquipmentFigure.equipment),
                    joinedload(EquipmentFigure.table_figure)
                )

            # Apply filters
            if filter_params:
                if filter_params.equipment_id:
                    query = query.filter(EquipmentFigure.equipment_id == filter_params.equipment_id)
                if filter_params.table_figure_id:
                    query = query.filter(EquipmentFigure.table_figure_id == filter_params.table_figure_id)

            # Get total count
            total_count = query.count()

            # Apply pagination
            if not fetchAll:
                query = query.order_by(EquipmentFigure.id).offset((page - 1) * count_per_page).limit(count_per_page)

            relations = query.all()

            # Convert to domain models
            result_items = []
            for relation in relations:
                if expand:
                    result_items.append(
                        DomainEquipmentFigureExpandedModel(
                            id=relation.id,
                            equipment_id=relation.equipment_id,
                            table_figure_id=relation.table_figure_id,
                            background_image_size=relation.background_image_size,
                            background_image_path=relation.background_image_path,
                            points_pt=relation.points_pt,  # Field name matches database model
                            bbox_relative=None,  # Deprecated - using points_pt instead
                            equipment=self._equipment_to_dto(relation.equipment) if hasattr(relation, 'equipment') and relation.equipment else None,
                            table_figure=self._table_figure_to_dto(relation.table_figure) if hasattr(relation, 'table_figure') and relation.table_figure else None,
                            created_at=datetime.now(),
                            updated_at=datetime.now(),
                            deleted_at=None,
                        )
                    )
                else:
                    result_items.append(
                        DomainEquipmentFigureResponseModel(
                            id=relation.id,
                            equipment_id=relation.equipment_id,
                            table_figure_id=relation.table_figure_id,
                            background_image_size=relation.background_image_size,
                            background_image_path=relation.background_image_path,
                            points_pt=relation.points_pt,  # Field name matches database model
                            bbox_relative=None,  # Deprecated - using points_pt instead
                            created_at=datetime.now(),
                            updated_at=datetime.now(),
                            deleted_at=None,
                        )
                    )

            return result_items, total_count

        except Exception as e:
            logger.error(f"Error getting paginated equipment figure relations: {str(e)}")
            raise e

    def create(self, equipment_figure_data: DomainEquipmentFigureCreateModel) -> DomainEquipmentFigureResponseModel:
        """Create a new equipment figure relation"""
        try:
            # Check if relation already exists
            existing_relation = (
                self.db.query(EquipmentFigure)
                .filter(
                    EquipmentFigure.equipment_id == equipment_figure_data.equipment_id,
                    EquipmentFigure.table_figure_id == equipment_figure_data.table_figure_id
                )
                .first()
            )

            if existing_relation:
                raise ValueError(f"Relation between equipment {equipment_figure_data.equipment_id} and table_figure {equipment_figure_data.table_figure_id} already exists")

            # Create new relation
            new_relation = EquipmentFigure(
                equipment_id=equipment_figure_data.equipment_id,
                table_figure_id=equipment_figure_data.table_figure_id,
                background_image_size=equipment_figure_data.background_image_size,
                background_image_path=equipment_figure_data.background_image_path,
                points_pt=equipment_figure_data.points_pt,
                # bbox_relative is deprecated - using points_pt instead
            )

            # Save to database
            self.db.add(new_relation)
            self.db.flush()

            # Create response model
            result = DomainEquipmentFigureResponseModel(
                id=new_relation.id,
                equipment_id=new_relation.equipment_id,
                table_figure_id=new_relation.table_figure_id,
                background_image_size=new_relation.background_image_size,
                background_image_path=new_relation.background_image_path,
                points_pt=new_relation.points_pt,
                bbox_relative=None,  # Deprecated - using points_pt instead
                created_at=datetime.now(),
                updated_at=datetime.now(),
                deleted_at=None,
            )

            # Commit transaction
            self.db.commit()

            return result

        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating equipment figure relation: {str(e)}")
            raise e

    def update(self, equipment_figure_data: DomainEquipmentFigureUpdateModel) -> DomainEquipmentFigureResponseModel:
        """Update an existing equipment figure relation"""
        try:
            relation = self.db.query(EquipmentFigure).filter(EquipmentFigure.id == equipment_figure_data.id).first()

            if not relation:
                raise ValueError(f"Equipment figure relation with ID {equipment_figure_data.id} not found")

            # Update fields only if provided
            if equipment_figure_data.equipment_id is not None:
                relation.equipment_id = equipment_figure_data.equipment_id
            if equipment_figure_data.table_figure_id is not None:
                relation.table_figure_id = equipment_figure_data.table_figure_id
            if equipment_figure_data.background_image_size is not None:
                # Convert BackgroundImageSize domain object to dict for JSON storage
                if hasattr(equipment_figure_data.background_image_size, 'dict'):
                    relation.background_image_size = equipment_figure_data.background_image_size.dict()
                else:
                    relation.background_image_size = equipment_figure_data.background_image_size
            if equipment_figure_data.background_image_path is not None:
                relation.background_image_path = equipment_figure_data.background_image_path
            if equipment_figure_data.points_pt is not None:
                # Direct assignment - points_pt is already a list
                relation.points_pt = equipment_figure_data.points_pt
            # bbox_relative is deprecated - using points_pt instead
            # Ignore bbox_relative if provided in update data

            # Save to database
            self.db.flush()

            # Create response model
            result = DomainEquipmentFigureResponseModel(
                id=relation.id,
                equipment_id=relation.equipment_id,
                table_figure_id=relation.table_figure_id,
                background_image_size=relation.background_image_size,
                background_image_path=relation.background_image_path,
                points_pt=relation.points_pt,  # Field name matches database model
                bbox_relative=None,  # Deprecated - using points_pt instead
                created_at=datetime.now(),
                updated_at=datetime.now(),
                deleted_at=None,
            )

            # Commit transaction
            self.db.commit()

            return result

        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating equipment figure relation: {str(e)}")
            raise e

    def delete(self, equipment_figure_id: str) -> None:
        """Delete an equipment figure relation by ID"""
        try:
            relation = self.db.query(EquipmentFigure).filter(EquipmentFigure.id == equipment_figure_id).first()

            if not relation:
                raise ValueError(f"Equipment figure relation with ID {equipment_figure_id} not found")

            # Delete relation
            self.db.delete(relation)
            self.db.flush()

            # Commit transaction
            self.db.commit()

        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting equipment figure relation: {str(e)}")
            raise e

    def _equipment_to_dto(self, equipment: Equipment) -> dict:
        """Convert equipment to dictionary with camelCase fields for application layer"""
        if not equipment:
            return None
        return {
            "id": equipment.id,
            "name": equipment.name,
            "status": equipment.status,
            "code": equipment.code,
            "jobId": equipment.job_id,
            "generationId": equipment.generation_id,
            "tableFigureId": equipment.table_figure_id,
            "roomId": equipment.room_id,
            "createdAt": equipment.created_at if equipment.created_at else datetime.now(),
            "updatedAt": equipment.updated_at if equipment.updated_at else datetime.now(),
            "deletedAt": equipment.deleted_at,
        }

    def _table_figure_to_dto(self, table_figure: TableFigure) -> dict:
        """Convert table_figure to dictionary with camelCase fields for application layer"""
        if not table_figure:
            return None
        return {
            "id": table_figure.id,
            "name": table_figure.name,
            "extractedType": table_figure.extracted_type,
            "uploadedDrawingType": table_figure.uploaded_drawing_type,
            "columns": table_figure.columns,
            "columnWithCode": table_figure.column_with_code,
            "records": table_figure.records,
            "jobId": table_figure.job_id,
            "createdAt": table_figure.created_at if table_figure.created_at else datetime.now(),
            "updatedAt": table_figure.updated_at if table_figure.updated_at else datetime.now(),
            "deletedAt": table_figure.deleted_at,
        }
