"""Style seed cards and the style profile (FR-11, docs/data-contract.md)."""

from typing import Annotated, Self
from uuid import UUID

from pydantic import AfterValidator, Field, StringConstraints, model_validator

from ._base import FitCheckModel
from ._types import Formality, ObjectKey, UtcDatetime, ensure_unique
from .enums import Category, Pattern, Subcategory
from .item import ColorList, check_subcategory

Weight = Annotated[float, Field(ge=-1, le=1, allow_inf_nan=False)]
WeightKey = Annotated[str, StringConstraints(pattern=r"^[a-z_]+:[a-z0-9_]+$")]


class StyleSeedItem(FitCheckModel):
    category: Category
    subcategory: Subcategory
    colors: ColorList
    pattern: Pattern
    formality: Formality

    @model_validator(mode="after")
    def _subcategory_belongs(self) -> Self:
        check_subcategory(self.category, self.subcategory)
        return self


class StyleSeedCard(FitCheckModel):
    """A flat-lay garment card. No people (OQ-09), so no body or presentation in the seed."""

    card_id: UUID
    image_key: ObjectKey
    items: Annotated[list[StyleSeedItem], Field(min_length=1)]


class StyleProfile(FitCheckModel):
    user_id: UUID
    weights: dict[WeightKey, Weight]
    seed_card_ids: Annotated[
        list[UUID], Field(min_length=5, max_length=10), AfterValidator(ensure_unique)
    ]
    updated_at: UtcDatetime
