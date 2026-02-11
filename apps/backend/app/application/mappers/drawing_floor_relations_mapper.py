from typing import Optional

from app.application.dtos.drawing_floor_dtos import (
    BackgroundImageSizeDto,
    BoundingBoxDto,
    CoordinatePointDto,
    DrawingFloorCreateRequestDto,
    DrawingFloorExpandResponseDto,
    DrawingFloorResponseDto,
    DrawingFloorUpdateRequestDto,
)
from app.domain.models.drawing_floor_models import (
    BackgroundImageSize,
    BoundingBox,
    CoordinatePoint,
    DomainDrawingFloorCreateModel,
    DomainDrawingFloorResponseModel,
    DomainDrawingFloorUpdateModel,
)

# Removed DomainDrawingFloorExpandedModel import as expand functionality is no longer used


class DrawingFloorRelationsMapper:
    """Mapper for Drawing Floor Relations"""

    @staticmethod
    def background_image_size_dto_to_domain(
        dto: Optional[BackgroundImageSizeDto],
    ) -> Optional[BackgroundImageSize]:
        """Convert BackgroundImageSizeDto to BackgroundImageSize domain model"""
        if dto is None:
            return None
        return BackgroundImageSize(width=dto.width, height=dto.height)

    @staticmethod
    def background_image_size_domain_to_dto(
        domain: Optional[BackgroundImageSize],
    ) -> Optional[BackgroundImageSizeDto]:
        """Convert BackgroundImageSize domain model to BackgroundImageSizeDto"""
        if domain is None:
            return None
        return BackgroundImageSizeDto(width=domain.width, height=domain.height)

    @staticmethod
    def coordinate_point_dto_to_domain(
        dto: Optional[CoordinatePointDto],
    ) -> Optional[CoordinatePoint]:
        """Convert CoordinatePointDto to CoordinatePoint domain model"""
        if dto is None:
            return None
        return CoordinatePoint(x=dto.x, y=dto.y)

    @staticmethod
    def coordinate_point_domain_to_dto(
        domain: Optional[CoordinatePoint],
    ) -> Optional[CoordinatePointDto]:
        """Convert CoordinatePoint domain model to CoordinatePointDto"""
        if domain is None:
            return None
        return CoordinatePointDto(x=domain.x, y=domain.y)

    @staticmethod
    def bounding_box_dto_to_domain(
        dto: Optional[BoundingBoxDto],
    ) -> Optional[BoundingBox]:
        """Convert BoundingBoxDto to BoundingBox domain model"""
        if dto is None:
            return None
        return BoundingBox(
            top_left=DrawingFloorRelationsMapper.coordinate_point_dto_to_domain(
                dto.top_left
            ),
            bottom_right=DrawingFloorRelationsMapper.coordinate_point_dto_to_domain(
                dto.bottom_right
            ),
        )

    @staticmethod
    def bounding_box_domain_to_dto(
        domain: Optional[BoundingBox],
    ) -> Optional[BoundingBoxDto]:
        """Convert BoundingBox domain model to BoundingBoxDto"""
        if domain is None:
            return None
        return BoundingBoxDto(
            top_left=DrawingFloorRelationsMapper.coordinate_point_domain_to_dto(
                domain.top_left
            ),
            bottom_right=DrawingFloorRelationsMapper.coordinate_point_domain_to_dto(
                domain.bottom_right
            ),
        )

    @staticmethod
    def drawing_floor_create_dto_to_domain(
        dto: DrawingFloorCreateRequestDto,
    ) -> DomainDrawingFloorCreateModel:
        """Convert DrawingFloorCreateRequestDto to DomainDrawingFloorCreateModel"""
        return DomainDrawingFloorCreateModel(
            drawing_id=dto.drawingId,
            floor_id=dto.floorId,
            background_image_size=DrawingFloorRelationsMapper.background_image_size_dto_to_domain(
                dto.backgroundImageSize
            ),
            background_image_path=dto.backgroundImagePath,
            points_pt=dto.pointsPt,  # Direct assignment - points as list
            bbox_relative=DrawingFloorRelationsMapper.bounding_box_dto_to_domain(
                dto.bboxRelative
            ),
        )

    @staticmethod
    def drawing_floor_update_dto_to_domain(
        id: str, dto: DrawingFloorUpdateRequestDto,
    ) -> DomainDrawingFloorUpdateModel:
        """Convert DrawingFloorUpdateRequestDto to DomainDrawingFloorUpdateModel"""
        return DomainDrawingFloorUpdateModel(
            id=id,
            drawing_id=dto.drawingId,
            floor_id=dto.floorId,
            background_image_size=DrawingFloorRelationsMapper.background_image_size_dto_to_domain(
                dto.backgroundImageSize
            ),
            background_image_path=dto.backgroundImagePath,
            points_pt=dto.pointsPt,  # Direct assignment - points as list
            bbox_relative=DrawingFloorRelationsMapper.bounding_box_dto_to_domain(
                dto.bboxRelative
            ),
        )

    @staticmethod
    def drawing_floor_response_domain_to_dto(
        domain: DomainDrawingFloorResponseModel,
    ) -> DrawingFloorResponseDto:
        """Convert DomainDrawingFloorResponseModel to DrawingFloorResponseDto"""
        return DrawingFloorResponseDto(
            id=domain.id,
            drawingId=domain.drawing_id,
            floorId=domain.floor_id,
            backgroundImageSize=DrawingFloorRelationsMapper.background_image_size_domain_to_dto(
                domain.background_image_size
            ),
            backgroundImagePath=domain.background_image_path,
            pointsPt=domain.points_pt,  # Direct assignment - points as list
            bboxRelative=DrawingFloorRelationsMapper.bounding_box_domain_to_dto(
                domain.bbox_relative
            ),
            createdAt=domain.created_at,
            updatedAt=domain.updated_at,
            deletedAt=domain.deleted_at,
        )

    @staticmethod
    def drawing_floor_expand_domain_to_dto(
        domain: DomainDrawingFloorResponseModel,
    ) -> DrawingFloorExpandResponseDto:
        """Convert DomainDrawingFloorResponseModel to DrawingFloorExpandResponseDto (for backward compatibility)"""
        return DrawingFloorExpandResponseDto(
            id=domain.id,
            drawingId=domain.drawing_id,
            floorId=domain.floor_id,
            backgroundImageSize=DrawingFloorRelationsMapper.background_image_size_domain_to_dto(
                domain.background_image_size
            ),
            backgroundImagePath=domain.background_image_path,
            pointsPt=domain.points_pt,  # Direct assignment - points as list
            bboxRelative=DrawingFloorRelationsMapper.bounding_box_domain_to_dto(
                domain.bbox_relative
            ),
            createdAt=domain.created_at,
            updatedAt=domain.updated_at,
            deletedAt=domain.deleted_at,
            drawing=None,  # No longer fetch related entities
            floor=None,    # No longer fetch related entities
        )
