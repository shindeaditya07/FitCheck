"""Feedback and comfort offset history (FR-04, FR-10, assumption A8)."""

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from services.api.models import ComfortOffsetHistory, Feedback

Builder = Callable[..., dict[str, Any]]

IDS = {
    "feedback_id": "77777777-7777-4777-8777-777777777777",
    "user_id": "11111111-1111-4111-8111-111111111111",
    "recommendation_id": "33333333-3333-4333-8333-333333333333",
    "outfit_id": "33333333-3333-4333-8333-333333333334",
}


def feedback_payload(weather: dict[str, Any], **overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        **IDS,
        "worn": True,
        "rating": "too_cold",
        "liked": True,
        "weather": weather,
        "offset_before_c": 0.0,
        "offset_after_c": -0.5,
        "created_at": "2026-12-27T20:00:00Z",
    }
    return {**base, **overrides}


@pytest.mark.req("FR-10")
def test_worn_feedback_loads(weather_summary: Builder) -> None:
    assert Feedback.model_validate(feedback_payload(weather_summary())).rating == "too_cold"


@pytest.mark.req("FR-10")
def test_liked_can_be_given_without_wearing(weather_summary: Builder) -> None:
    ok = feedback_payload(weather_summary(), worn=False, rating=None, offset_after_c=0.0)
    assert Feedback.model_validate(ok).liked is True


@pytest.mark.req("FR-10")
def test_a_comfort_rating_needs_a_worn_outfit(weather_summary: Builder) -> None:
    """A8: too cold or too warm is only known after wearing."""
    bad = feedback_payload(weather_summary(), worn=False, offset_after_c=0.0)
    with pytest.raises(ValidationError, match="worn"):
        Feedback.model_validate(bad)


@pytest.mark.req("FR-10")
def test_only_worn_feedback_moves_the_offset(weather_summary: Builder) -> None:
    bad = feedback_payload(weather_summary(), worn=False, rating=None, offset_after_c=-0.5)
    with pytest.raises(ValidationError, match="offset"):
        Feedback.model_validate(bad)


@pytest.mark.req("FR-10")
@pytest.mark.parametrize(
    "override", [{"rating": "perfect"}, {"offset_after_c": 6.5}, {"offset_before_c": 0.2}]
)
def test_feedback_rejects_bad_values(weather_summary: Builder, override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Feedback.model_validate(feedback_payload(weather_summary(), **override))


def history(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "user_id": IDS["user_id"],
        "changed_at": "2026-12-27T20:00:00Z",
        "from_c": 0.0,
        "to_c": -0.5,
        "cause": "feedback",
        "feedback_id": IDS["feedback_id"],
    }
    return {**base, **overrides}


@pytest.mark.req("FR-04")
def test_history_rows_for_each_cause() -> None:
    assert ComfortOffsetHistory.model_validate(history())
    assert ComfortOffsetHistory.model_validate(history(cause="setup", feedback_id=None))
    assert ComfortOffsetHistory.model_validate(
        history(cause="manual_reset", feedback_id=None, to_c=0.0)
    )


@pytest.mark.req("FR-04")
@pytest.mark.parametrize(
    "override",
    [
        {"feedback_id": None},
        {"cause": "setup"},
        {"cause": "tuning"},
        {"to_c": 7.0},
    ],
)
def test_history_cause_and_feedback_id_must_agree(override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        ComfortOffsetHistory.model_validate(history(**override))
