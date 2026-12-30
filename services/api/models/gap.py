"""A wardrobe gap (FR-12, docs/data-contract.md "Gap"). Computed on request, not stored in v1."""

from datetime import date
from typing import Annotated

from pydantic import AfterValidator, Field

from ._base import FitCheckModel
from ._types import NonEmptyStr, RuleId, ensure_unique
from .enums import Category, GapHorizon, Occasion


class Gap(FitCheckModel):
    slot: Category
    reason: NonEmptyStr
    rule_ids: Annotated[
        list[RuleId], AfterValidator(ensure_unique)
    ]  # may be empty: no items at all
    days: Annotated[list[date], Field(min_length=1), AfterValidator(ensure_unique)]
    occasions: Annotated[list[Occasion], Field(min_length=1), AfterValidator(ensure_unique)]
    horizon: GapHorizon
