"""User and comfort answers (FR-04, docs/data-contract.md "User")."""

from uuid import UUID

from ._base import FitCheckModel
from ._types import ComfortOffset, FiniteFloat, NonEmptyStr, UtcDatetime
from .enums import RainWindTolerance


class ComfortAnswers(FitCheckModel):
    shorts_from_c: FiniteFloat
    jacket_from_c: FiniteFloat
    rain_wind_tolerance: RainWindTolerance


class User(FitCheckModel):
    user_id: UUID
    display_name: NonEmptyStr  # free text, never used to infer anything
    default_city_id: int | None  # GeoNames ID
    comfort_answers: ComfortAnswers | None  # null until Phase 2 setup
    comfort_offset_c: ComfortOffset
    created_at: UtcDatetime
