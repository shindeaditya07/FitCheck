"""Feedback on a recommendation (FR-10, assumption A8, docs/data-contract.md "Feedback")."""

from typing import Self
from uuid import UUID

from pydantic import StrictBool, model_validator

from ._base import FitCheckModel
from ._types import ComfortOffset, UtcDatetime
from .enums import Rating
from .weather import WeatherSummary


class Feedback(FitCheckModel):
    feedback_id: UUID
    user_id: UUID
    recommendation_id: UUID
    outfit_id: UUID
    worn: StrictBool
    rating: Rating | None
    liked: StrictBool | None
    weather: WeatherSummary  # the BRD's "weather snapshot", kept as a summary (C6)
    offset_before_c: ComfortOffset
    offset_after_c: ComfortOffset
    created_at: UtcDatetime

    @model_validator(mode="after")
    def _only_worn_feedback_counts(self) -> Self:
        if self.rating is not None and not self.worn:
            raise ValueError("a comfort rating needs worn = true (A8)")
        if not self.worn and self.offset_after_c != self.offset_before_c:
            raise ValueError("only worn feedback changes the comfort offset (A8)")
        return self
