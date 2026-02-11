"""Drawing-room relations mapper for converting between DTOs and domain models."""

from app.application.dtos.drawing_room_dtos import (
    BackgroundImageSizeDto,
    BoundingBoxDto,
    CoordinatePointDto,
    DrawingRoomCreateRequestDto,
    DrawingRoomResponseDto,
    DrawingRoomUpdateRequestDto,
)
from app.domain.models.drawing_room_models import (
    BackgroundImageSize,
    BoundingBox,
    CoordinatePoint,
    DomainDrawingRoomCreateModel,
    DomainDrawingRoomResponseModel,
    DomainDrawingRoomUpdateModel,
)


class DrawingRoomRelationsMapper:
    """Mapper for drawing-room relation conversions."""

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
    def to_domain_create_model(dto: DrawingRoomCreateRequestDto) -> DomainDrawingRoomCreateModel:
        """Convert application create DTO to domain create model."""
        # Calculate points_pt from bboxRelative if provided
        points_pt = dto.pointsPt
        if not points_pt and dto.bboxRelative:
            # Get coordinates from bboxRelative
            x_top_left = dto.bboxRelative.top_left.x
            y_top_left = dto.bboxRelative.top_left.y
            x_bottom_right = dto.bboxRelative.bottom_right.x
            y_bottom_right = dto.bboxRelative.bottom_right.y

            # Check if coordinates are relative (0-1 range) and convert to pixels
            if dto.backgroundImageSize and all(0 <= coord <= 1 for coord in [x_top_left, y_top_left, x_bottom_right, y_bottom_right]):
                # Convert relative coordinates (0-1) to pixel coordinates
                width = dto.backgroundImageSize.width
                height = dto.backgroundImageSize.height
                x_top_left *= width
                y_top_left *= height
                x_bottom_right *= width
                y_bottom_right *= height

            # Create rectangle points array: top-left, top-right, bottom-right, bottom-left
            points_pt = [
                x_top_left, y_top_left,          # top-left
                x_bottom_right, y_top_left,      # top-right
                x_bottom_right, y_bottom_right,  # bottom-right
                x_top_left, y_bottom_right       # bottom-left
            ]

        return DomainDrawingRoomCreateModel(
            drawing_id=dto.drawingId,
            room_id=dto.roomId,
            background_image_size=(
                DrawingRoomRelationsMapper._dto_to_domain_bg_size(dto.backgroundImageSize)
                if dto.backgroundImageSize else None
            ),
            background_image_path=dto.backgroundImagePath,
            points_pt=points_pt,
        )

    @staticmethod
    def to_domain_update_model(relation_id: str, dto: DrawingRoomUpdateRequestDto) -> DomainDrawingRoomUpdateModel:
        """Convert application update DTO to domain update model."""
        # Calculate points_pt from bboxRelative if provided
        points_pt = dto.pointsPt
        if not points_pt and dto.bboxRelative:
            # Get coordinates from bboxRelative
            x_top_left = dto.bboxRelative.top_left.x
            y_top_left = dto.bboxRelative.top_left.y
            x_bottom_right = dto.bboxRelative.bottom_right.x
            y_bottom_right = dto.bboxRelative.bottom_right.y

            # Check if coordinates are relative (0-1 range) and convert to pixels
            if dto.backgroundImageSize and all(0 <= coord <= 1 for coord in [x_top_left, y_top_left, x_bottom_right, y_bottom_right]):
                # Convert relative coordinates (0-1) to pixel coordinates
                width = dto.backgroundImageSize.width
                height = dto.backgroundImageSize.height
                x_top_left *= width
                y_top_left *= height
                x_bottom_right *= width
                y_bottom_right *= height

            # Create rectangle points array: top-left, top-right, bottom-right, bottom-left
            points_pt = [
                x_top_left, y_top_left,          # top-left
                x_bottom_right, y_top_left,      # top-right
                x_bottom_right, y_bottom_right,  # bottom-right
                x_top_left, y_bottom_right       # bottom-left
            ]

        return DomainDrawingRoomUpdateModel(
            id=relation_id,
            drawing_id=dto.drawingId,
            room_id=dto.roomId,
            background_image_size=(
                DrawingRoomRelationsMapper._dto_to_domain_bg_size(dto.backgroundImageSize)
                if dto.backgroundImageSize else None
            ),
            background_image_path=dto.backgroundImagePath,
            points_pt=points_pt,
        )

    @staticmethod
    def to_application_response_dto(domain_model: DomainDrawingRoomResponseModel) -> DrawingRoomResponseDto:
        """Convert domain response model to application response DTO."""
        return DrawingRoomResponseDto(
            id=domain_model.id,
            drawingId=domain_model.drawing_id,
            roomId=domain_model.room_id,
            backgroundImageSize=(
                DrawingRoomRelationsMapper._domain_to_dto_bg_size(domain_model.background_image_size)
                if domain_model.background_image_size else None
            ),
            backgroundImagePath=domain_model.background_image_path,
            pointsPt=domain_model.points_pt,  # Direct assignment - points as list
            bboxRelative=(
                DrawingRoomRelationsMapper._domain_to_dto_bbox(domain_model.bbox_relative)
                if domain_model.bbox_relative else None
            ),
            createdAt=domain_model.created_at,
            updatedAt=domain_model.updated_at,
            deletedAt=domain_model.deleted_at,
        )
