"""Recommendation, Outfit and Exclusion (FR-07, FR-08, FR-09, NFR-05)."""

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from services.api.models import Exclusion, Outfit, Recommendation

Builder = Callable[..., dict[str, Any]]

TOP = "22222222-2222-4222-8222-222222222222"
BOTTOM = "44444444-4444-4444-8444-444444444444"
ONE_PIECE = "66666666-6666-4666-8666-666666666666"


@pytest.mark.req("FR-08")
def test_top_and_bottom_outfit_loads(outfit: Builder) -> None:
    assert Outfit.model_validate(outfit()).one_piece_id is None


@pytest.mark.req("FR-08")
def test_one_piece_outfit_loads(outfit: Builder) -> None:
    assert Outfit.model_validate(outfit(top_id=None, bottom_id=None, one_piece_id=ONE_PIECE))


@pytest.mark.req("FR-08")
@pytest.mark.parametrize(
    "override",
    [
        {"top_id": None},
        {"bottom_id": None},
        {"top_id": None, "bottom_id": None},
        {"one_piece_id": ONE_PIECE},
        {"top_id": None, "one_piece_id": ONE_PIECE},
        {"footwear_id": None},
        {"rank": 0},
    ],
)
def test_outfit_is_top_plus_bottom_or_one_piece_with_footwear(
    outfit: Builder, override: dict[str, Any]
) -> None:
    with pytest.raises(ValidationError):
        Outfit.model_validate(outfit(**override))


@pytest.mark.req("FR-09")
def test_reason_is_at_most_160_characters(outfit: Builder) -> None:
    Outfit.model_validate(outfit(reason="x" * 160))
    with pytest.raises(ValidationError):
        Outfit.model_validate(outfit(reason="x" * 161))
    with pytest.raises(ValidationError):
        Outfit.model_validate(outfit(reason=""))


@pytest.mark.req("NFR-05")
def test_exclusion_records_rule_version_and_inputs(exclusion: Builder) -> None:
    assert Exclusion.model_validate(exclusion()).inputs["threshold_c"] == 18


@pytest.mark.req("NFR-05")
@pytest.mark.parametrize(
    "override",
    [{"inputs": {}}, {"rule_id": "ELIG-9"}, {"rule_version": "1.0"}, {"reason": ""}],
)
def test_exclusion_needs_inputs_a_rule_id_and_a_version(
    exclusion: Builder, override: dict[str, Any]
) -> None:
    with pytest.raises(ValidationError):
        Exclusion.model_validate(exclusion(**override))


@pytest.mark.req("FR-08")
def test_valid_recommendation_loads(recommendation: Builder) -> None:
    assert Recommendation.model_validate(recommendation()).ranking_source == "rules_only"


@pytest.mark.req("FR-08")
def test_ranks_run_from_one_without_gaps(recommendation: Builder, outfit: Builder) -> None:
    two = [outfit(), outfit(outfit_id=ONE_PIECE, rank=2)]
    assert Recommendation.model_validate(recommendation(outfits=two))
    for ranks in ([2], [1, 3], [1, 1]):
        outfits = [
            outfit(outfit_id=f"00000000-0000-4000-8000-00000000000{i}", rank=r)
            for i, r in enumerate(ranks)
        ]
        with pytest.raises(ValidationError, match="rank"):
            Recommendation.model_validate(recommendation(outfits=outfits))


@pytest.mark.req("FR-08")
def test_an_empty_result_names_the_empty_slots(recommendation: Builder) -> None:
    ok = recommendation(outfits=[], empty_slots=["outer"])
    assert Recommendation.model_validate(ok).empty_slots == ["outer"]
    with pytest.raises(ValidationError, match="empty_slots"):
        Recommendation.model_validate(recommendation(outfits=[], empty_slots=[]))
    with pytest.raises(ValidationError):
        Recommendation.model_validate(recommendation(outfits=[], empty_slots=["hat"]))


@pytest.mark.req("FR-09")
def test_a_model_ranked_recommendation_records_model_and_prompt(recommendation: Builder) -> None:
    ranked = recommendation(ranking_source="model", model="m-1", prompt_version="0.1.0")
    assert Recommendation.model_validate(ranked).model == "m-1"
    with pytest.raises(ValidationError, match="model"):
        Recommendation.model_validate(recommendation(ranking_source="model"))
    with pytest.raises(ValidationError, match="model"):
        Recommendation.model_validate(recommendation(ranking_source="model", model="m-1"))


@pytest.mark.req("FR-09")
def test_rules_only_means_no_model_and_no_fallback_reason(recommendation: Builder) -> None:
    with pytest.raises(ValidationError, match="rules_only"):
        Recommendation.model_validate(recommendation(model="m-1", prompt_version="0.1.0"))
    with pytest.raises(ValidationError, match="fallback_reason"):
        Recommendation.model_validate(recommendation(fallback_reason="timeout"))


@pytest.mark.req("FR-09")
@pytest.mark.parametrize(
    "reason",
    ["timeout", "provider_error", "validation_failed:R2", "over_budget", "circuit_open"],
)
def test_rules_fallback_needs_one_of_the_documented_reasons(
    recommendation: Builder, reason: str
) -> None:
    ok = recommendation(ranking_source="rules_fallback", fallback_reason=reason)
    assert Recommendation.model_validate(ok).fallback_reason == reason


@pytest.mark.req("FR-09")
@pytest.mark.parametrize("reason", [None, "validation_failed", "validation_failed:2", "bogus"])
def test_rules_fallback_rejects_missing_or_unknown_reasons(
    recommendation: Builder, reason: str | None
) -> None:
    with pytest.raises(ValidationError):
        Recommendation.model_validate(
            recommendation(ranking_source="rules_fallback", fallback_reason=reason)
        )


def test_fallback_reason_is_only_for_a_fallback(recommendation: Builder) -> None:
    with pytest.raises(ValidationError, match="fallback_reason"):
        Recommendation.model_validate(
            recommendation(
                ranking_source="model",
                model="m-1",
                prompt_version="0.1.0",
                fallback_reason="timeout",
            )
        )


@pytest.mark.parametrize(
    "override",
    [
        {"rules_version": "1.0"},
        {"brd_version": ""},
        {"latency_ms": -1},
        {"windows": []},
        {"windows": ["night", "night"]},
        {"window": "today"},
        {"occasion": "gala"},
    ],
)
def test_recommendation_rejects_bad_values(
    recommendation: Builder, override: dict[str, Any]
) -> None:
    with pytest.raises(ValidationError):
        Recommendation.model_validate(recommendation(**override))


@pytest.mark.req("FR-08")
def test_a_recommendation_survives_a_json_round_trip(recommendation: Builder) -> None:
    loaded = Recommendation.model_validate(recommendation())
    as_json = loaded.model_dump_json()
    assert '"created_at":"2026-12-26T09:00:00Z"' in as_json
    assert Recommendation.model_validate_json(as_json) == loaded
