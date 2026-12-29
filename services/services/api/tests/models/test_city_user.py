"""City, User and comfort answers (FR-01, FR-04, NFR-01)."""

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from services.api.models import City, User

Builder = Callable[..., dict[str, Any]]


@pytest.mark.req("FR-01")
def test_valid_city_loads(city: Builder) -> None:
    assert City.model_validate(city()).timezone == "Europe/Dublin"


@pytest.mark.req("FR-01")
@pytest.mark.parametrize(
    "override",
    [
        {"latitude": 91},
        {"latitude": -91},
        {"longitude": 181},
        {"country_code": "ie"},
        {"country_code": "IRL"},
        {"timezone": "Mars/Phobos"},
        {"name": ""},
        {"city_id": 0},
    ],
)
def test_city_rejects_bad_values(city: Builder, override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        City.model_validate(city(**override))


@pytest.mark.req("NFR-01")
@pytest.mark.parametrize("field", ["latitude", "longitude", "lat", "lon", "device_location", "ip"])
def test_a_user_carries_no_location_beyond_a_city_id(user: Builder, field: str) -> None:
    with pytest.raises(ValidationError, match="extra"):
        User.model_validate(user(**{field: 1.0}))


@pytest.mark.req("FR-04")
def test_user_with_comfort_answers(user: Builder) -> None:
    answers = {"shorts_from_c": 22.0, "jacket_from_c": 16.0, "rain_wind_tolerance": "medium"}
    assert User.model_validate(user(comfort_answers=answers)).comfort_answers is not None


@pytest.mark.req("FR-04")
@pytest.mark.parametrize(
    "answers",
    [
        {"shorts_from_c": 22.0, "jacket_from_c": 16.0, "rain_wind_tolerance": "extreme"},
        {"shorts_from_c": 22.0, "jacket_from_c": 16.0},
        {"shorts_from_c": float("nan"), "jacket_from_c": 16.0, "rain_wind_tolerance": "low"},
    ],
)
def test_comfort_answers_reject_bad_values(user: Builder, answers: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        User.model_validate(user(comfort_answers=answers))


@pytest.mark.req("FR-04")
@pytest.mark.parametrize("offset", [6.5, -6.5, 0.3])
def test_user_offset_must_be_a_half_degree_step_within_the_cap(
    user: Builder, offset: float
) -> None:
    with pytest.raises(ValidationError):
        User.model_validate(user(comfort_offset_c=offset))


def test_default_city_is_optional_but_present(user: Builder) -> None:
    assert User.model_validate(user(default_city_id=None)).default_city_id is None
    payload = user()
    del payload["default_city_id"]
    with pytest.raises(ValidationError):
        User.model_validate(payload)
