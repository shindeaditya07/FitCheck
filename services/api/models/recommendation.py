"""Recommendation, Outfit and Exclusion (FR-07 to FR-09, NFR-05, docs/data-contract.md)."""

from datetime import date
from typing import Annotated, Self
from uuid import UUID

from pydantic import (
    AfterValidator,
    Field,
    JsonValue,
    StringConstraints,
    model_validator,
)

from ._base import FitCheckModel
from ._types import (
    FiniteFloat,
    NonEmptyStr,
    NonNegativeInt,
    RuleId,
    SemVer,
    UtcDatetime,
    ensure_unique,
)
from .enums import Category, Occasion, RankingSource, ReasonSource
from .weather import WeatherSummary, Windows

# FR-09: a failed ranking falls back to rules order for one of these reasons.
FallbackReason = Annotated[
    str,
    StringConstraints(
        pattern=r"^(timeout|provider_error|over_budget|circuit_open|validation_failed:R[1-9]\d*)$"
    ),
]


class Exclusion(FitCheckModel):
    """One failed rule for one item. An item that fails three rules has three of these."""

    item_id: UUID
    rule_id: RuleId
    rule_version: SemVer
    inputs: Annotated[dict[str, JsonValue], Field(min_length=1)]  # what was compared
    reason: NonEmptyStr


class Outfit(FitCheckModel):
    outfit_id: UUID
    rank: Annotated[int, Field(ge=1, strict=True)]
    top_id: UUID | None
    bottom_id: UUID | None
    one_piece_id: UUID | None
    outer_id: UUID | None
    footwear_id: UUID
    prescore: FiniteFloat
    reason: Annotated[str, StringConstraints(min_length=1, max_length=160)]  # R4
    reason_source: ReasonSource

    @model_validator(mode="after")
    def _top_and_bottom_or_one_piece(self) -> Self:
        separates = self.top_id is not None and self.bottom_id is not None
        neither = self.top_id is None and self.bottom_id is None
        if self.one_piece_id is None and not separates:
            raise ValueError("an outfit needs top_id and bottom_id, or one_piece_id")
        if self.one_piece_id is not None and not neither:
            raise ValueError("a one-piece replaces top and bottom; set one or the other")
        return self


class Recommendation(FitCheckModel):
    recommendation_id: UUID
    user_id: UUID
    created_at: UtcDatetime
    occasion: Occasion
    date: date
    windows: Windows
    snapshot_id: UUID | None  # null once the snapshot has expired
    weather: WeatherSummary
    rules_version: SemVer
    brd_version: NonEmptyStr
    prescore_weights: dict[str, FiniteFloat]
    ranking_source: RankingSource
    fallback_reason: FallbackReason | None
    model: NonEmptyStr | None
    prompt_version: SemVer | None
    latency_ms: NonNegativeInt
    outfits: list[Outfit]
    empty_slots: Annotated[list[Category], AfterValidator(ensure_unique)]
    exclusions: list[Exclusion]

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if [o.rank for o in self.outfits] != list(range(1, len(self.outfits) + 1)):
            raise ValueError("outfit rank must run 1, 2, 3 ... in order with no gaps")
        if not self.outfits and not self.empty_slots:
            raise ValueError("empty_slots must name what is missing when there are no outfits")
        if (self.model is None) != (self.prompt_version is None):
            raise ValueError("model and prompt_version are set together or not at all")
        match self.ranking_source:
            case RankingSource.RULES_ONLY:
                if self.model is not None:
                    raise ValueError("rules_only means no model was called")
                if self.fallback_reason is not None:
                    raise ValueError("fallback_reason applies only to rules_fallback")
            case RankingSource.MODEL:
                if self.model is None:
                    raise ValueError("a model-ranked recommendation records its model and prompt")
                if self.fallback_reason is not None:
                    raise ValueError("fallback_reason applies only to rules_fallback")
            case RankingSource.RULES_FALLBACK:
                if self.fallback_reason is None:
                    raise ValueError("rules_fallback needs a fallback_reason")
        return self
