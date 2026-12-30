"""Comfort offset history, append-only (FR-04, FR-10, docs/data-contract.md)."""

from typing import Self
from uuid import UUID

from pydantic import model_validator

from ._base import FitCheckModel
from ._types import ComfortOffset, UtcDatetime
from .enums import OffsetCause


class ComfortOffsetHistory(FitCheckModel):
    user_id: UUID
    changed_at: UtcDatetime
    from_c: ComfortOffset
    to_c: ComfortOffset
    cause: OffsetCause
    feedback_id: UUID | None

    @model_validator(mode="after")
    def _feedback_id_goes_with_the_feedback_cause(self) -> Self:
        if (self.cause is OffsetCause.FEEDBACK) != (self.feedback_id is not None):
            raise ValueError("feedback_id is set exactly when cause is feedback")
        return self
