"""Field types shared by the models (docs/data-contract.md, "Conventions")."""

import math
from datetime import UTC, datetime, timedelta
from typing import Annotated

from pydantic import (
    AfterValidator,
    AwareDatetime,
    Field,
    PlainSerializer,
    StringConstraints,
)

# data-contract.md User.comfort_offset_c and assumption A15: step 0.5 °C, cap ±6 °C.
COMFORT_OFFSET_STEP_C = 0.5
COMFORT_OFFSET_CAP_C = 6.0


def _require_utc(value: datetime) -> datetime:
    if value.utcoffset() != timedelta(0):
        raise ValueError("timestamps must be in UTC")
    return value.astimezone(UTC)


def _as_z(value: datetime) -> str:
    return value.astimezone(UTC).isoformat().replace("+00:00", "Z")


def _on_half_degree_step(value: float) -> float:
    steps = value / COMFORT_OFFSET_STEP_C
    if not math.isclose(steps, round(steps), abs_tol=1e-9):
        raise ValueError(f"must be a multiple of {COMFORT_OFFSET_STEP_C}")
    return value


def _not_a_url(value: str) -> str:
    if "://" in value or "?" in value or value.startswith("/"):
        raise ValueError("must be an object key, never a URL or path")
    return value


def ensure_unique[T](values: list[T]) -> list[T]:
    if len(set(values)) != len(values):
        raise ValueError("values must be unique")
    return values


# ISO-8601, timezone-aware, UTC only, written with a trailing Z.
UtcDatetime = Annotated[
    AwareDatetime,
    AfterValidator(_require_utc),
    PlainSerializer(_as_z, return_type=str, when_used="json"),
]

ComfortOffset = Annotated[
    float,
    Field(ge=-COMFORT_OFFSET_CAP_C, le=COMFORT_OFFSET_CAP_C, allow_inf_nan=False),
    AfterValidator(_on_half_degree_step),
]

Warmth = Annotated[int, Field(ge=1, le=5, strict=True)]
Formality = Annotated[int, Field(ge=1, le=5, strict=True)]
Percent = Annotated[float, Field(ge=0, le=100, allow_inf_nan=False)]
NonNegativeFloat = Annotated[float, Field(ge=0, allow_inf_nan=False)]
NonNegativeInt = Annotated[int, Field(ge=0, strict=True)]
FiniteFloat = Annotated[float, Field(allow_inf_nan=False)]

NonEmptyStr = Annotated[str, StringConstraints(min_length=1)]
SemVer = Annotated[str, StringConstraints(pattern=r"^\d+\.\d+\.\d+$")]
RuleId = Annotated[str, StringConstraints(pattern=r"^ELIG-\d{2}$")]
ObjectKey = Annotated[str, StringConstraints(min_length=1), AfterValidator(_not_a_url)]
