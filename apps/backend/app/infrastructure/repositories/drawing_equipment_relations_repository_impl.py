import logging
from typing import List, Optional, Tuple

from sqlalchemy.orm import Session

from app.db.models.drawing_equipment import DrawingEquipment
from app.db.models.equipment import Equipment
from app.domain.interfaces.drawing_equipment_repository_interface import (
    DrawingEquipmentRepositoryInterface,
)
from app.domain.models.drawing_equipment_relations_models import (
    DomainDrawingEquipmentRelationsCreateModel,
    DomainDrawingEquipmentRelationsFilterModel,
    DomainDrawingEquipmentRelationsResponseModel,
    DomainDrawingEquipmentRelationsUpdateModel,
)
from app.infrastructure.repositories.base_mysql_repository import BaseMySqlRepository


class DrawingEquipmentRelationsRepositoryImpl(DrawingEquipmentRepositoryInterface, BaseMySqlRepository):
    """Implementation of drawing equipment relations repository"""

    def __init__(self, db_session: Session):
        super().__init__(db_session)
        self.logger = logging.getLogger(__name__)
        # For backward compatibility, keep db_session as an alias
        self.db_session = self.session

    def _to_domain_model(self, db_model: DrawingEquipment) -> DomainDrawingEquipmentRelationsResponseModel:
        """Convert database model to domain model"""
        return DomainDrawingEquipmentRelationsResponseModel(
            id=db_model.id,
            drawingId=db_model.drawing_id,
            equipmentId=db_model.equipment_id,
            background_image_size=db_model.background_image_size,
            background_image_path=db_model.background_image_path,
            points_pt=db_model.points_pt,
        )

    def get_by_id(self, drawing_equipment_relation_id: str) -> Optional[DomainDrawingEquipmentRelationsResponseModel]:
        """Get drawing equipment relation by ID"""
        try:
            db_model = self.db_session.query(DrawingEquipment).filter(
                DrawingEquipment.id == drawing_equipment_relation_id
            ).first()

            if db_model is None:
                return None

            return self._to_domain_model(db_model)
        except Exception as e:
            self.logger.error(f"Error getting drawing equipment relation by ID {drawing_equipment_relation_id}: {e}")
            return None

    def get_by_drawing_and_equipment(self, drawing_id: str, equipment_id: str) -> Optional[DomainDrawingEquipmentRelationsResponseModel]:
        """Get drawing equipment relation by drawing and equipment IDs"""
        try:
            db_model = self.db_session.query(DrawingEquipment).filter(
                DrawingEquipment.drawing_id == drawing_id,
                DrawingEquipment.equipment_id == equipment_id
            ).first()

            if db_model is None:
                return None

            return self._to_domain_model(db_model)
        except Exception as e:
            self.logger.error(f"Error getting drawing equipment relation by drawing {drawing_id} and equipment {equipment_id}: {e}")
            return None

    def get_paginated(
        self, page: int, count_per_page: int, filter_params: Optional[DomainDrawingEquipmentRelationsFilterModel] = None, fetchAll: bool = False
    ) -> Tuple[List[DomainDrawingEquipmentRelationsResponseModel], int, int]:
        """Get paginated drawing equipment relations"""
        try:
            query = self.db_session.query(DrawingEquipment)

            # Apply filters
            if filter_params:
                if filter_params.drawing_id:
                    query = query.filter(DrawingEquipment.drawing_id == filter_params.drawing_id)
                if filter_params.equipment_id:
                    query = query.filter(DrawingEquipment.equipment_id == filter_params.equipment_id)
                if filter_params.equipment_name:
                    query = query.join(Equipment, DrawingEquipment.equipment_id == Equipment.id).filter(Equipment.name.like(f"%{filter_params.equipment_name}%"))

            # Get total count
            total_count = query.count()

            # Apply pagination
            if not fetchAll:
                offset = (page - 1) * count_per_page
                query = query.offset(offset).limit(count_per_page)

            db_models = query.all()

            # Convert to domain models
            domain_models = [self._to_domain_model(db_model) for db_model in db_models]

            return domain_models, total_count, page
        except Exception as e:
            self.logger.error(f"Error getting paginated drawing equipment relations: {e}")
            return [], 0, page

    def create(self, drawing_equipment_relations_data: DomainDrawingEquipmentRelationsCreateModel) -> Optional[DomainDrawingEquipmentRelationsResponseModel]:
        """Create new drawing equipment relation"""
        try:
            db_model = DrawingEquipment(
                drawing_id=drawing_equipment_relations_data.drawingId,
                equipment_id=drawing_equipment_relations_data.equipmentId,
                background_image_size=drawing_equipment_relations_data.background_image_size,
                background_image_path=drawing_equipment_relations_data.background_image_path,
                points_pt=drawing_equipment_relations_data.points_pt,
            )

            self.db_session.add(db_model)
            self.db_session.commit()
            self.db_session.refresh(db_model)

            return self._to_domain_model(db_model)
        except Exception as e:
            self.logger.error(f"Error creating drawing equipment relation: {e}")
            self.db_session.rollback()
            return None

    def update(self, drawing_equipment_relation_data: DomainDrawingEquipmentRelationsUpdateModel) -> DomainDrawingEquipmentRelationsResponseModel:
        """Update existing drawing equipment relation"""
        try:
            db_model = self.db_session.query(DrawingEquipment).filter(
                DrawingEquipment.id == drawing_equipment_relation_data.id
            ).first()

            if db_model is None:
                raise ValueError(f"Drawing equipment relation with ID {drawing_equipment_relation_data.id} not found")

            # Update fields
            db_model.drawing_id = drawing_equipment_relation_data.drawingId
            db_model.equipment_id = drawing_equipment_relation_data.equipmentId

            # Convert domain objects to dict for JSON storage
            if drawing_equipment_relation_data.background_image_size is not None:
                if hasattr(drawing_equipment_relation_data.background_image_size, 'dict'):
                    db_model.background_image_size = drawing_equipment_relation_data.background_image_size.dict()
                else:
                    db_model.background_image_size = drawing_equipment_relation_data.background_image_size

            db_model.background_image_path = drawing_equipment_relation_data.background_image_path

            if drawing_equipment_relation_data.points_pt is not None:
                if hasattr(drawing_equipment_relation_data.points_pt, 'dict'):
                    db_model.points_pt = drawing_equipment_relation_data.points_pt.dict()
                else:
                    db_model.points_pt = drawing_equipment_relation_data.points_pt

            self.db_session.commit()
            self.db_session.refresh(db_model)

            return self._to_domain_model(db_model)
        except Exception as e:
            self.logger.error(f"Error updating drawing equipment relation: {e}")
            self.db_session.rollback()
            raise

    def delete(self, drawing_equipment_relation: str) -> None:
        """Delete drawing equipment relation"""
        try:
            db_model = self.db_session.query(DrawingEquipment).filter(
                DrawingEquipment.id == drawing_equipment_relation
            ).first()

            if db_model is None:
                raise ValueError(f"Drawing equipment relation with ID {drawing_equipment_relation} not found")

            self.db_session.delete(db_model)
            self.db_session.commit()
        except Exception as e:
            self.logger.error(f"Error deleting drawing equipment relation: {e}")
            self.db_session.rollback()
            raise
