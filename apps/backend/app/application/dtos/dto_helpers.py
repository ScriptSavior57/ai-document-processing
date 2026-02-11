# defines of the helper functions for field

from datetime import datetime
from typing import Optional

from pydantic import Field  # type: ignore


def field_str(
    description: str,
    example: Optional[str] = "Example string",
    default: Optional[str] = None,
    min_length: Optional[int] = 1,
    max_length: Optional[int] = 255,
):
    return Field(
        default=default,
        description=description,
        example=example,
        min_length=min_length,
        max_length=max_length,
    )


def field_uuid(
    description: str,
    default: Optional[str] = None,
):
    return Field(
        default=default,
        description=f"UUID of the ***{description}***",
        example="00000000-0000-0000-0000-000000000000",
        min_length=36,
        max_length=36,
    )


def field_int(
    description: str,
    example: Optional[int] = 1,
    default: Optional[int] = None,
    ge: Optional[int] = None,
    le: Optional[int] = None,
    gt: Optional[int] = None,
    lt: Optional[int] = None,
):
    return Field(
        default=default,
        description=description,
        example=example,
        ge=ge,
        le=le,
        gt=gt,
        lt=lt,
    )


def field_date(
    description: str,
    default: Optional[datetime] = None,
):
    return Field(
        default=default,
        description=description,
        example=datetime.now(),
    )
