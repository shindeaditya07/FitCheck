"""Closed enums match data-contract.md exactly, and no value names a gender or a wearer."""

import re
from enum import StrEnum

import pytest

from scripts.copy_check import WORDS
from services.api.models import enums

pytestmark = pytest.mark.req("NFR-06")

EXPECTED: dict[type[StrEnum], set[str]] = {
    enums.Category: {"top", "bottom", "one_piece", "outer", "footwear"},
    enums.Sleeve: {"sleeveless", "short", "long"},
    enums.Length: {"short", "knee", "long"},
    enums.Color: {
        "black",
        "white",
        "grey",
        "navy",
        "blue",
        "green",
        "red",
        "pink",
        "purple",
        "yellow",
        "orange",
        "brown",
        "beige",
        "multi",
    },
    enums.Pattern: {"solid", "stripe", "check", "floral", "print", "other"},
    enums.TagSource: {"manual", "model"},
    enums.FieldSource: {"confirmed", "corrected"},
    enums.Occasion: {"office", "casual", "date", "outdoor_event"},
    enums.TimeWindow: {"morning", "afternoon", "evening", "night"},
    enums.WeatherSource: {"live", "last_success"},
    enums.RuleSource: {"brd", "proposed"},
    enums.RuleKind: {
        "attribute_threshold",
        "warmth_range",
        "required_slot",
        "formality_range",
        "missing_attribute",
    },
    enums.RuleBasis: {"personal_feels_like", "raw_forecast", "occasion", "item"},
    enums.RankingSource: {"rules_only", "model", "rules_fallback"},
    enums.ReasonSource: {"model", "template"},
    enums.RainWindTolerance: {"low", "medium", "high"},
    enums.Rating: {"too_cold", "just_right", "too_warm"},
    enums.OffsetCause: {"setup", "feedback", "manual_reset"},
    enums.ModelPurpose: {"rank", "tag_photo"},
    enums.ModelOutcome: {"ok", "timeout", "provider_error", "validation_failed", "over_budget"},
    enums.GapHorizon: {"this_week", "beyond_this_week"},
    enums.Band: {"B1", "B2", "B3", "B4", "B5", "B6"},
}


@pytest.mark.parametrize("enum_type", list(EXPECTED), ids=lambda e: e.__name__)
def test_enum_values_match_the_contract(enum_type: type[StrEnum]) -> None:
    assert {member.value for member in enum_type} == EXPECTED[enum_type]


def test_subcategories_match_the_contract_table() -> None:
    expected = {
        "top": {
            "t_shirt",
            "tank",
            "polo",
            "shirt",
            "knit_top",
            "sweater",
            "sweatshirt",
            "hoodie",
            "other_top",
        },
        "bottom": {
            "jeans",
            "trousers",
            "chinos",
            "joggers",
            "leggings",
            "shorts",
            "skirt",
            "other_bottom",
        },
        "one_piece": {"dress", "jumpsuit", "overalls", "other_one_piece"},
        "outer": {"jacket", "coat", "raincoat", "blazer", "cardigan", "vest", "other_outer"},
        "footwear": {
            "sneakers",
            "boots",
            "dress_shoes",
            "loafers",
            "sandals",
            "heeled_shoes",
            "other_footwear",
        },
    }
    actual = {c.value: {s.value for s in subs} for c, subs in enums.SUBCATEGORIES.items()}
    assert actual == expected
    assert {s.value for s in enums.Subcategory} == set().union(*expected.values())


def test_no_enum_value_contains_a_gendered_word() -> None:
    gendered = {word.lower() for word in WORDS}
    values = [m.value for e in EXPECTED for m in e] + [s.value for s in enums.Subcategory]
    for value in values:
        tokens = set(re.split(r"[_:\s]+", value.lower()))
        assert not tokens & gendered, value
