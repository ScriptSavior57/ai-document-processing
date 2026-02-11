from typing import TypeVar

from app.domain.models.shared.entity.bbox_item import BBoxItem
from app.domain.models.shared.value_object.entity_item import EntityItem

T = TypeVar("T")
EntityItemT = TypeVar("EntityItemT", bound=EntityItem)
BBoxItemT = TypeVar("BBoxItemT", bound=BBoxItem)
