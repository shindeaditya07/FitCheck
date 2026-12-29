"""Shared field types: UTC timestamps, comfort offsets, strict integers (data-contract.md)."""

import json
from datetime import datetime, timedelta

import pytest
from pydantic import BaseModel, ValidationError

from services.api.models._types import ComfortOffset, UtcDatetime
from services.api.models.item import ItemAttributes


class Stamp(BaseModel):
    at: UtcDatetime


class Offset(BaseModel):
    value: ComfortOffset


def test_utc_timestamp_with_z_is_accepted() -> None:
    stamp = Stamp.model_validate({"at": "2026-12-26T09:00:00Z"})
    assert stamp.at.utcoffset() == timedelta(0)


def test_naive_timestamp_is_rejected() -> None:
    with pytest.raises(ValidationError):
        Stamp.model_validate({"at": "2026-12-26T09:00:00"})
    with pytest.raises(ValidationError):
        Stamp.model_validate({"at": datetime(2026, 12, 26, 9, 0)})


def test_non_utc_offset_is_rejected() -> None:
    with pytest.raises(ValidationError, match="UTC"):
        Stamp.model_validate({"at": "2026-12-26T09:00:00+05:30"})


def test_timestamps_serialise_with_trailing_z() -> None:
    dumped = json.loads(Stamp.model_validate({"at": "2026-12-26T09:00:00Z"}).model_dump_json())
    assert dumped == {"at": "2026-12-26T09:00:00Z"}


@pytest.mark.parametrize("value", [-6.0, -0.5, 0.0, 0.5, 3.0, 6.0])
def test_comfort_offset_accepts_half_degree_steps_inside_the_cap(value: float) -> None:
    assert Offset(value=value).value == value


@pytest.mark.parametrize("value", [6.5, -6.5, 0.3, 0.25, float("nan"), float("inf")])
def test_comfort_offset_rejects_off_step_out_of_range_and_non_finite(value: float) -> None:
    with pytest.raises(ValidationError):
        Offset(value=value)


def test_strict_integers_reject_booleans_and_strings() -> None:
    base = {
        "category": "top",
        "subcategory": "t_shirt",
        "sleeve": "short",
        "length": None,
        "colors": ["navy"],
        "pattern": "solid",
        "formality": 2,
        "waterproof": False,
    }
    for bad in (True, "3", 2.5):
        with pytest.raises(ValidationError):
            ItemAttributes.model_validate({**base, "warmth": bad})
