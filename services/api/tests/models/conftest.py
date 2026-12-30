"""Builders for the model tests. Each returns a fresh, valid payload; a test changes one field."""

import copy
from collections.abc import Callable
from typing import Any

import pytest

Payload = dict[str, Any]
Builder = Callable[..., Payload]

NOW = "2026-12-26T09:00:00Z"
LATER = "2026-12-26T10:00:00Z"
USER_ID = "11111111-1111-4111-8111-111111111111"
ITEM_ID = "22222222-2222-4222-8222-222222222222"
OTHER_ID = "33333333-3333-4333-8333-333333333333"


def builder(base: Payload) -> Builder:
    def build(**overrides: Any) -> Payload:
        payload = copy.deepcopy(base)
        payload.update(overrides)
        return payload

    return build


@pytest.fixture
def item_attrs() -> Builder:
    return builder(
        {
            "category": "top",
            "subcategory": "t_shirt",
            "sleeve": "short",
            "length": None,
            "colors": ["navy"],
            "pattern": "solid",
            "warmth": 2,
            "formality": 2,
            "waterproof": False,
        }
    )


@pytest.fixture
def item(item_attrs: Builder) -> Builder:
    return builder(
        item_attrs(
            item_id=ITEM_ID,
            user_id=USER_ID,
            name="Navy tee",
            last_worn_on=None,
            photo_key=None,
            tag_source="manual",
            field_sources=None,
            created_at=NOW,
            updated_at=LATER,
        )
    )


@pytest.fixture
def city() -> Builder:
    return builder(
        {
            "city_id": 2964574,
            "name": "Dublin",
            "admin1": "Leinster",
            "country_code": "IE",
            "latitude": 53.33306,
            "longitude": -6.24889,
            "timezone": "Europe/Dublin",
        }
    )


@pytest.fixture
def user() -> Builder:
    return builder(
        {
            "user_id": USER_ID,
            "display_name": "Sam",
            "default_city_id": 2964574,
            "comfort_answers": None,
            "comfort_offset_c": 0.0,
            "created_at": NOW,
        }
    )


@pytest.fixture
def rule() -> Builder:
    return builder(
        {
            "rule_id": "ELIG-01",
            "source": "brd",
            "kind": "attribute_threshold",
            "applies_to": ["top", "one_piece"],
            "params": {"feels_min_below_c": 18, "sleeve": "sleeveless"},
            "basis": "personal_feels_like",
            "reason_template": "Sleeveless below 18 °C feels-like",
        }
    )


@pytest.fixture
def weather_hour() -> Builder:
    return builder(
        {
            "time": "2026-12-27T06:00:00Z",
            "apparent_temperature": 10.0,
            "precipitation_probability": 20.0,
            "wind_speed_10m": 12.0,
            "uv_index": 0.5,
        }
    )


@pytest.fixture
def weather_summary() -> Builder:
    return builder(
        {
            "apparent_min_c": 10.0,
            "apparent_max_c": 16.0,
            "feels_min_c": 10.5,
            "feels_max_c": 16.5,
            "comfort_offset_c": 0.5,
            "precip_prob_max": 20.0,
            "wind_max_kmh": 12.0,
            "uv_max": 3.0,
            "band_min": "B4",
            "band_max": "B3",
            "fetched_at": NOW,
            "source": "live",
        }
    )


@pytest.fixture
def weather_snapshot(weather_hour: Builder, weather_summary: Builder) -> Builder:
    return builder(
        {
            "snapshot_id": OTHER_ID,
            "user_id": USER_ID,
            "fetched_at": NOW,
            "source": "live",
            "date": "2026-12-27",
            "windows": ["morning", "afternoon"],
            "hourly": [weather_hour()],
            "aggregates": weather_summary(),
            "expires_at": "2027-01-25T09:00:00Z",
        }
    )


@pytest.fixture
def outfit() -> Builder:
    return builder(
        {
            "outfit_id": OTHER_ID,
            "rank": 1,
            "top_id": ITEM_ID,
            "bottom_id": "44444444-4444-4444-8444-444444444444",
            "one_piece_id": None,
            "outer_id": None,
            "footwear_id": "55555555-5555-4555-8555-555555555555",
            "prescore": 0.8,
            "reason": "Warm enough for 10 °C feels-like and fits the casual range.",
            "reason_source": "template",
        }
    )


@pytest.fixture
def exclusion() -> Builder:
    return builder(
        {
            "item_id": ITEM_ID,
            "rule_id": "ELIG-01",
            "rule_version": "1.0.0",
            "inputs": {"feels_min_c": 12.5, "threshold_c": 18, "sleeve": "sleeveless"},
            "reason": "Sleeveless below 18 °C feels-like",
        }
    )


@pytest.fixture
def recommendation(outfit: Builder, exclusion: Builder, weather_summary: Builder) -> Builder:
    return builder(
        {
            "recommendation_id": OTHER_ID,
            "user_id": USER_ID,
            "created_at": NOW,
            "occasion": "casual",
            "date": "2026-12-27",
            "windows": ["morning"],
            "snapshot_id": None,
            "weather": weather_summary(),
            "rules_version": "1.0.0",
            "brd_version": "0.1",
            "prescore_weights": {"recency": 0.5, "formality": 0.5},
            "ranking_source": "rules_only",
            "fallback_reason": None,
            "model": None,
            "prompt_version": None,
            "latency_ms": 120,
            "outfits": [outfit()],
            "empty_slots": [],
            "exclusions": [exclusion()],
        }
    )
