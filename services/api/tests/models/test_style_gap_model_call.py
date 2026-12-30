"""Style profile and seed cards (FR-11), gaps (FR-12) and model call records (DR-03)."""

from typing import Any

import pytest
from pydantic import ValidationError

from services.api.models import Gap, ModelCall, StyleProfile, StyleSeedCard

CARD_IDS = [f"00000000-0000-4000-8000-00000000000{i}" for i in range(1, 8)]
USER = "11111111-1111-4111-8111-111111111111"


def profile(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "user_id": USER,
        "weights": {"color:navy": 0.4, "pattern:solid": -0.2},
        "seed_card_ids": CARD_IDS[:5],
        "updated_at": "2026-12-26T09:00:00Z",
    }
    return {**base, **overrides}


@pytest.mark.req("FR-11")
def test_valid_style_profile_loads() -> None:
    assert StyleProfile.model_validate(profile()).weights["color:navy"] == 0.4


@pytest.mark.req("FR-11")
@pytest.mark.parametrize(
    "override",
    [
        {"weights": {"color:navy": 1.1}},
        {"weights": {"color:navy": -1.1}},
        {"weights": {"navy": 0.2}},
        {"weights": {"Color:Navy": 0.2}},
        {"seed_card_ids": CARD_IDS[:4]},
        {"seed_card_ids": [*CARD_IDS, *CARD_IDS[:4]]},
        {"seed_card_ids": [CARD_IDS[0]] * 5},
    ],
)
def test_style_profile_rejects_bad_values(override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        StyleProfile.model_validate(profile(**override))


@pytest.mark.req("FR-11")
def test_seed_card_items_follow_the_item_shape_rules() -> None:
    item = {
        "category": "top",
        "subcategory": "shirt",
        "colors": ["white"],
        "pattern": "solid",
        "formality": 4,
    }
    card = {"card_id": CARD_IDS[0], "image_key": "seed/01.png", "items": [item]}
    assert StyleSeedCard.model_validate(card)
    with pytest.raises(ValidationError, match="does not belong"):
        StyleSeedCard.model_validate({**card, "items": [{**item, "subcategory": "jeans"}]})
    with pytest.raises(ValidationError):
        StyleSeedCard.model_validate({**card, "items": []})
    with pytest.raises(ValidationError):
        StyleSeedCard.model_validate({**card, "image_key": "https://cdn.example.com/01.png"})


def gap(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "slot": "outer",
        "reason": "No waterproof outer layer",
        "rule_ids": ["ELIG-02"],
        "days": ["2026-12-31", "2027-01-01"],
        "occasions": ["office", "casual"],
        "horizon": "this_week",
    }
    return {**base, **overrides}


@pytest.mark.req("FR-12")
def test_valid_gap_loads() -> None:
    assert Gap.model_validate(gap()).slot == "outer"
    assert Gap.model_validate(gap(rule_ids=[]))  # an empty closet has no exclusion behind it


@pytest.mark.req("FR-12")
@pytest.mark.parametrize(
    "override",
    [
        {"slot": "hat"},
        {"reason": ""},
        {"rule_ids": ["ELIG-2"]},
        {"days": []},
        {"days": ["2026-12-31", "2026-12-31"]},
        {"occasions": []},
        {"occasions": ["gala"]},
        {"horizon": "next_year"},
    ],
)
def test_gap_rejects_bad_values(override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Gap.model_validate(gap(**override))


def call(**overrides: Any) -> dict[str, Any]:
    base: dict[str, Any] = {
        "call_id": "99999999-9999-4999-8999-999999999999",
        "purpose": "rank",
        "model": "m-1",
        "prompt_version": "0.1.0",
        "prompt_hash": "abc123",
        "input_tokens": 900,
        "output_tokens": 120,
        "latency_ms": 2100,
        "cost_inr": 0.04,
        "outcome": "ok",
        "created_at": "2026-12-26T09:00:00Z",
    }
    return {**base, **overrides}


@pytest.mark.req("DR-03")
def test_valid_model_call_loads() -> None:
    assert ModelCall.model_validate(call()).outcome == "ok"


@pytest.mark.req("DR-03")
@pytest.mark.parametrize(
    "override",
    [
        {"input_tokens": -1},
        {"output_tokens": 1.5},
        {"latency_ms": -5},
        {"cost_inr": -0.01},
        {"purpose": "chat"},
        {"outcome": "mostly_ok"},
        {"prompt_hash": ""},
    ],
)
def test_model_call_rejects_bad_values(override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        ModelCall.model_validate(call(**override))


@pytest.mark.req("DR-03")
@pytest.mark.req("NFR-01")
@pytest.mark.parametrize(
    "field", ["prompt", "prompt_text", "item_names", "photo", "photo_bytes", "response"]
)
def test_a_model_call_record_cannot_hold_content(field: str) -> None:
    """No prompt text, item content or photo bytes are stored (data-contract.md ModelCall)."""
    with pytest.raises(ValidationError, match="extra"):
        ModelCall.model_validate(call(**{field: "anything"}))
