"""Item (FR-05, BRD section 8, docs/data-contract.md "Item")."""

from datetime import date
from typing import Annotated, Self
from uuid import UUID

from pydantic import AfterValidator, Field, StrictBool, StringConstraints, model_validator

from ._base import FitCheckModel
from ._types import Formality, ObjectKey, UtcDatetime, Warmth, ensure_unique
from .enums import (
    LENGTH_CATEGORIES,
    SLEEVE_CATEGORIES,
    SUBCATEGORIES,
    Category,
    Color,
    FieldSource,
    Length,
    Pattern,
    Sleeve,
    Subcategory,
    TagSource,
)

ColorList = Annotated[list[Color], Field(min_length=1, max_length=3), AfterValidator(ensure_unique)]


def check_subcategory(category: Category, subcategory: Subcategory) -> None:
    if subcategory not in SUBCATEGORIES[category]:
        raise ValueError(f"subcategory {subcategory.value} does not belong to {category.value}")


class ItemAttributes(FitCheckModel):
    """The garment fields the rules engine reads. Fixture and case items load through this."""

    category: Category
    subcategory: Subcategory
    sleeve: Sleeve | None
    length: Length | None
    colors: ColorList
    pattern: Pattern
    warmth: Warmth
    formality: Formality
    waterproof: StrictBool

    @model_validator(mode="after")
    def _check_shape(self) -> Self:
        check_subcategory(self.category, self.subcategory)
        needs_sleeve = self.category in SLEEVE_CATEGORIES
        if needs_sleeve and self.sleeve is None:
            raise ValueError("sleeve is required for top and one_piece")
        if not needs_sleeve and self.sleeve is not None:
            raise ValueError("sleeve must be null unless the category is top or one_piece")
        needs_length = self.category in LENGTH_CATEGORIES
        if needs_length and self.length is None:
            raise ValueError("length is required for bottom and one_piece")
        if not needs_length and self.length is not None:
            raise ValueError("length must be null unless the category is bottom or one_piece")
        return self


TAGGABLE_FIELDS = frozenset(ItemAttributes.model_fields)


class Item(ItemAttributes):
    item_id: UUID
    user_id: UUID
    name: Annotated[str, StringConstraints(max_length=60)] | None
    last_worn_on: date | None
    photo_key: ObjectKey | None
    tag_source: TagSource
    field_sources: dict[str, FieldSource] | None
    created_at: UtcDatetime
    updated_at: UtcDatetime

    @model_validator(mode="after")
    def _check_provenance(self) -> Self:
        if self.tag_source is TagSource.MANUAL:
            if self.field_sources is not None:
                raise ValueError("field_sources must be null when tag_source is manual")
        else:
            if not self.field_sources:
                raise ValueError("field_sources is required when tag_source is model")
            unknown = set(self.field_sources) - TAGGABLE_FIELDS
            if unknown:
                raise ValueError(f"field_sources names unknown field(s): {sorted(unknown)}")
        if self.updated_at < self.created_at:
            raise ValueError("updated_at cannot be earlier than created_at")
        return self
