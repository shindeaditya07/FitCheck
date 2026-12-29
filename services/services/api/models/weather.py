"""Weather snapshot, hours and summary (FR-02, NFR-04, docs/data-contract.md "WeatherSnapshot").

A snapshot has no city or coordinates (C7): timestamped snapshots per city would form a location
history. The last forecast per city lives in `forecast_cache`, one row, overwritten.
"""

import math
from datetime import date
from typing import Annotated, Self
from uuid import UUID

from pydantic import AfterValidator, Field, model_validator

from ._base import FitCheckModel
from ._types import (
    FiniteFloat,
    NonNegativeFloat,
    Percent,
    UtcDatetime,
    ensure_unique,
)
from .enums import Band, TimeWindow, WeatherSource

Windows = Annotated[list[TimeWindow], Field(min_length=1), AfterValidator(ensure_unique)]


class WeatherHour(FitCheckModel):
    time: UtcDatetime
    apparent_temperature: FiniteFloat
    # The provider can omit rain probability for some hours (OQ-16); the engine then assumes the
    # worst case and the explain view says the value was missing.
    precipitation_probability: Percent | None
    wind_speed_10m: NonNegativeFloat
    uv_index: NonNegativeFloat


class WeatherSummary(FitCheckModel):
    apparent_min_c: FiniteFloat
    apparent_max_c: FiniteFloat
    feels_min_c: FiniteFloat
    feels_max_c: FiniteFloat
    comfort_offset_c: FiniteFloat
    precip_prob_max: Percent
    wind_max_kmh: NonNegativeFloat
    uv_max: NonNegativeFloat
    band_min: Band
    band_max: Band
    fetched_at: UtcDatetime
    source: WeatherSource

    @model_validator(mode="after")
    def _feels_like_is_apparent_plus_offset(self) -> Self:
        """spec.md 9.1: feels_min = apparent_min + offset, feels_max = apparent_max + offset."""
        if self.apparent_min_c > self.apparent_max_c:
            raise ValueError("apparent_min_c cannot exceed apparent_max_c")
        if not math.isclose(
            self.feels_min_c, self.apparent_min_c + self.comfort_offset_c, abs_tol=1e-6
        ):
            raise ValueError("feels_min_c must equal apparent_min_c + comfort_offset_c")
        if not math.isclose(
            self.feels_max_c, self.apparent_max_c + self.comfort_offset_c, abs_tol=1e-6
        ):
            raise ValueError("feels_max_c must equal apparent_max_c + comfort_offset_c")
        return self


class WeatherSnapshot(FitCheckModel):
    snapshot_id: UUID
    user_id: UUID
    fetched_at: UtcDatetime  # when the provider answered, not when it was shown
    source: WeatherSource
    date: date  # local date in the city's time zone, today to +6 days (OQ-26)
    windows: Windows
    hourly: Annotated[list[WeatherHour], Field(min_length=1)]
    aggregates: WeatherSummary
    expires_at: UtcDatetime

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if self.aggregates.fetched_at != self.fetched_at or self.aggregates.source != self.source:
            raise ValueError("aggregates must carry the same fetched_at and source as the snapshot")
        if self.expires_at <= self.fetched_at:
            raise ValueError("expires_at must be later than fetched_at")
        return self
