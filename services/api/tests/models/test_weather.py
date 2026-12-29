"""Weather snapshots and summaries (FR-02, NFR-04, data-contract.md WeatherSnapshot)."""

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from services.api.models import WeatherHour, WeatherSnapshot, WeatherSummary

Builder = Callable[..., dict[str, Any]]

pytestmark = pytest.mark.req("FR-02")


def test_valid_snapshot_loads(weather_snapshot: Builder) -> None:
    snapshot = WeatherSnapshot.model_validate(weather_snapshot())
    assert [w.value for w in snapshot.windows] == ["morning", "afternoon"]


def test_hour_allows_a_missing_rain_probability(weather_hour: Builder) -> None:
    """OQ-16: the provider can omit rain probability; the engine then assumes the worst case."""
    assert WeatherHour.model_validate(weather_hour(precipitation_probability=None))


@pytest.mark.parametrize(
    "override",
    [
        {"precipitation_probability": 101},
        {"precipitation_probability": -1},
        {"wind_speed_10m": -0.1},
        {"uv_index": -1},
        {"apparent_temperature": float("nan")},
    ],
)
def test_hour_rejects_impossible_values(weather_hour: Builder, override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        WeatherHour.model_validate(weather_hour(**override))


def test_summary_feels_like_is_apparent_plus_offset(weather_summary: Builder) -> None:
    WeatherSummary.model_validate(weather_summary())
    with pytest.raises(ValidationError, match="feels_min_c"):
        WeatherSummary.model_validate(weather_summary(feels_min_c=11.0))
    with pytest.raises(ValidationError, match="feels_max_c"):
        WeatherSummary.model_validate(weather_summary(feels_max_c=17.0))


def test_summary_minimum_cannot_exceed_maximum(weather_summary: Builder) -> None:
    with pytest.raises(ValidationError, match="apparent_min_c"):
        WeatherSummary.model_validate(weather_summary(apparent_min_c=20.0, feels_min_c=20.5))


@pytest.mark.parametrize("override", [{"band_min": "B7"}, {"precip_prob_max": 120}, {"uv_max": -1}])
def test_summary_rejects_bad_values(weather_summary: Builder, override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        WeatherSummary.model_validate(weather_summary(**override))


@pytest.mark.req("NFR-04")
def test_last_success_source_is_accepted_and_carries_its_timestamp(
    weather_snapshot: Builder, weather_summary: Builder
) -> None:
    stale = "2026-12-26T06:00:00Z"
    snapshot = weather_snapshot(
        source="last_success",
        fetched_at=stale,
        aggregates=weather_summary(source="last_success", fetched_at=stale),
        expires_at="2027-01-25T06:00:00Z",
    )
    assert WeatherSnapshot.model_validate(snapshot).source == "last_success"


@pytest.mark.req("NFR-04")
def test_summary_must_agree_with_its_snapshot_about_source_and_time(
    weather_snapshot: Builder, weather_summary: Builder
) -> None:
    with pytest.raises(ValidationError, match="aggregates"):
        WeatherSnapshot.model_validate(
            weather_snapshot(aggregates=weather_summary(source="last_success"))
        )
    with pytest.raises(ValidationError, match="aggregates"):
        WeatherSnapshot.model_validate(
            weather_snapshot(aggregates=weather_summary(fetched_at="2026-12-26T08:00:00Z"))
        )


@pytest.mark.req("NFR-01")
@pytest.mark.parametrize("field", ["city", "city_id", "latitude", "longitude"])
def test_a_snapshot_has_no_city_or_coordinates(weather_snapshot: Builder, field: str) -> None:
    """C7: snapshots stored per city with timestamps would form a location history."""
    with pytest.raises(ValidationError, match="extra"):
        WeatherSnapshot.model_validate(weather_snapshot(**{field: 1}))


@pytest.mark.parametrize(
    "windows", [[], ["morning", "morning"], ["now"], ["tomorrow"], ["midnight"]]
)
def test_windows_are_a_non_empty_set_of_the_four_windows(
    weather_snapshot: Builder, windows: list[str]
) -> None:
    with pytest.raises(ValidationError):
        WeatherSnapshot.model_validate(weather_snapshot(windows=windows))


def test_old_single_window_field_is_gone(weather_snapshot: Builder) -> None:
    """OQ-26 replaced `window` with `date` and `windows`."""
    with pytest.raises(ValidationError, match="extra"):
        WeatherSnapshot.model_validate(weather_snapshot(window="today"))


def test_snapshot_needs_hours_and_a_later_expiry(weather_snapshot: Builder) -> None:
    with pytest.raises(ValidationError):
        WeatherSnapshot.model_validate(weather_snapshot(hourly=[]))
    with pytest.raises(ValidationError, match="expires_at"):
        WeatherSnapshot.model_validate(weather_snapshot(expires_at="2026-12-26T09:00:00Z"))
