"""Floor-room relations mapper for converting between DTOs and domain models."""

from app.application.dtos.floor_room_dtos import (
    BackgroundImageSizeDto,
    BoundingBoxDto,
    CoordinatePointDto,
    FloorRoomCreateRequestDto,
    FloorRoomResponseDto,
    FloorRoomUpdateRequestDto,
)
from app.domain.models.floor_room_models import (
    BackgroundImageSize,
    BoundingBox,
    CoordinatePoint,
    DomainFloorRoomCreateModel,
    DomainFloorRoomResponseModel,
    DomainFloorRoomUpdateModel,
)


class FloorRoomRelationsMapper:
    """Mapper for floor-room relation conversions."""

    @staticmethod
    def _dto_to_domain_bbox(bbox_dto: BoundingBoxDto) -> BoundingBox:
        """Convert DTO BoundingBox to domain BoundingBox."""
        return BoundingBox(
            top_left=CoordinatePoint(x=bbox_dto.top_left.x, y=bbox_dto.top_left.y),
            bottom_right=CoordinatePoint(x=bbox_dto.bottom_right.x, y=bbox_dto.bottom_right.y)
        )

    @staticmethod
    def _domain_to_dto_bbox(bbox: BoundingBox) -> BoundingBoxDto:
        """Convert domain BoundingBox to DTO BoundingBox."""
        return BoundingBoxDto(
            top_left=CoordinatePointDto(x=bbox.top_left.x, y=bbox.top_left.y),
            bottom_right=CoordinatePointDto(x=bbox.bottom_right.x, y=bbox.bottom_right.y)
        )

    @staticmethod
    def _dto_to_domain_bg_size(bg_size_dto: BackgroundImageSizeDto) -> BackgroundImageSize:
        """Convert DTO BackgroundImageSize to domain BackgroundImageSize."""
        return BackgroundImageSize(width=bg_size_dto.width, height=bg_size_dto.height)

    @staticmethod
    def _domain_to_dto_bg_size(bg_size: BackgroundImageSize) -> BackgroundImageSizeDto:
        """Convert domain BackgroundImageSize to DTO BackgroundImageSize."""
        return BackgroundImageSizeDto(width=bg_size.width, height=bg_size.height)

    @staticmethod
    def to_domain_create_model(dto: FloorRoomCreateRequestDto) -> DomainFloorRoomCreateModel:
        """Convert application create DTO to domain create model."""
        return DomainFloorRoomCreateModel(
            floor_id=dto.floorId,
            room_id=dto.roomId,
            background_image_size=(
                FloorRoomRelationsMapper._dto_to_domain_bg_size(dto.backgroundImageSize)
                if dto.backgroundImageSize else None
            ),
            background_image_path=dto.backgroundImagePath,
            points_pt=dto.pointsPt,
        )

    @staticmethod
    def to_domain_update_model(relation_id: str, dto: FloorRoomUpdateRequestDto) -> DomainFloorRoomUpdateModel:
        """Convert application update DTO to domain update model."""
        return DomainFloorRoomUpdateModel(
            id=relation_id,
            floor_id=dto.floorId,
            room_id=dto.roomId,
            background_image_size=(
                FloorRoomRelationsMapper._dto_to_domain_bg_size(dto.backgroundImageSize)
                if dto.backgroundImageSize else None
            ),
            background_image_path=dto.backgroundImagePath,
            points_pt=dto.pointsPt,
        )

    @staticmethod
    def to_application_response_dto(domain_model: DomainFloorRoomResponseModel) -> FloorRoomResponseDto:
        """Convert domain response model to application response DTO."""
        return FloorRoomResponseDto(
            id=domain_model.id,
            floorId=domain_model.floor_id,
            roomId=domain_model.room_id,
            backgroundImageSize=(
                FloorRoomRelationsMapper._domain_to_dto_bg_size(domain_model.background_image_size)
                if domain_model.background_image_size else None
            ),
            backgroundImagePath=domain_model.background_image_path,
            pointsPt=domain_model.points_pt,
            createdAt=domain_model.created_at,
            updatedAt=domain_model.updated_at,
            deletedAt=domain_model.deleted_at,
        )
