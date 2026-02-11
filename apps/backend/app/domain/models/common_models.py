
from pydantic import BaseModel, Field


class BackgroundImageSize(BaseModel):
    width: float = Field(..., gt=0)
    height: float = Field(..., gt=0)


class CoordinatePoint(BaseModel):
    x: float
    y: float


class BoundingBox(BaseModel):
    top_left: CoordinatePoint
    bottom_right: CoordinatePoint

    def validate_coordinates(self) -> bool:
        return (self.bottom_right.x > self.top_left.x and
                self.bottom_right.y > self.top_left.y)
