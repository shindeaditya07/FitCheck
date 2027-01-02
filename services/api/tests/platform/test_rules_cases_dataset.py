"""Structure checks for evals/datasets/rules_cases.jsonl (reference-closets.md section 3.1).

These do not run the rules engine (it does not exist yet). They keep the authored data well formed
so the engine's eval fails on behaviour, not on a typo in a case.
"""

import json
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.req("FR-07")

DATASET = Path(__file__).resolve().parents[4] / "evals" / "datasets" / "rules_cases.jsonl"

CATEGORIES = {"top", "bottom", "one_piece", "outer", "footwear"}
SUBCATEGORIES = {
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
OCCASIONS = {"office", "casual", "date", "outdoor_event"}
RULES = {f"ELIG-0{n}" for n in range(1, 9)}
ITEM_KEYS = {
    "category",
    "subcategory",
    "sleeve",
    "length",
    "colors",
    "pattern",
    "warmth",
    "formality",
    "waterproof",
}
WEATHER_KEYS = {"apparent_min_c", "apparent_max_c", "precip_prob_max", "wind_max_kmh"}
CASE_KEYS = {
    "id",
    "item",
    "weather",
    "comfort_offset_c",
    "occasion",
    "expected",
    "expected_rules",
    "labelled_by",
    "labelled_on",
    "notes",
}


def load() -> list[dict[str, Any]]:
    return [json.loads(line) for line in DATASET.read_text(encoding="utf-8").splitlines() if line]


CASES = load()


def test_dataset_is_not_empty_and_ids_are_unique() -> None:
    ids = [c["id"] for c in CASES]
    assert len(ids) == len(set(ids)) > 0


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_case_is_well_formed(case: dict[str, Any]) -> None:
    assert set(case) == CASE_KEYS
    item, weather = case["item"], case["weather"]
    assert set(item) == ITEM_KEYS and set(weather) == WEATHER_KEYS
    assert item["category"] in CATEGORIES
    assert item["subcategory"] in SUBCATEGORIES[item["category"]]
    if "ELIG-08" in case["expected_rules"]:
        # ELIG-08 cases are items with a missing attribute a rule needs (OQ-29): at least one
        # attribute the category needs is null; whatever is present still passes its enum.
        needed = {
            "top": ("sleeve", "warmth", "formality"),
            "one_piece": ("sleeve", "warmth", "formality"),
            "bottom": ("length", "warmth", "formality"),
            "outer": ("waterproof", "warmth", "formality"),
            "footwear": ("formality",),
        }[item["category"]]
        assert any(item[f] is None for f in needed)
        for field in ("warmth", "formality"):
            assert item[field] is None or 1 <= item[field] <= 5
    else:
        assert 1 <= item["warmth"] <= 5 and 1 <= item["formality"] <= 5
        assert isinstance(item["waterproof"], bool)
        # data-contract.md: sleeve for top and one_piece, length for bottom and one_piece, else null
        needs_sleeve = item["category"] in {"top", "one_piece"}
        needs_length = item["category"] in {"bottom", "one_piece"}
        assert (item["sleeve"] is not None) == needs_sleeve
        assert (item["length"] is not None) == needs_length
    assert weather["apparent_min_c"] <= weather["apparent_max_c"]
    precip = weather["precip_prob_max"]
    assert precip is None or 0 <= precip <= 100
    assert -6.0 <= case["comfort_offset_c"] <= 6.0
    assert case["comfort_offset_c"] * 2 == int(case["comfort_offset_c"] * 2)  # multiples of 0.5
    assert case["occasion"] in OCCASIONS
    assert case["expected"] in {"eligible", "excluded"}
    assert set(case["expected_rules"]) <= RULES
    assert (case["expected"] == "excluded") == bool(case["expected_rules"])
    assert case["labelled_by"] and case["labelled_on"] and case["notes"]


@pytest.mark.parametrize("rule", [f"ELIG-0{n}" for n in range(1, 9)])
def test_each_authored_rule_has_at_least_five_cases_in_each_direction(rule: str) -> None:
    fired = sum(1 for c in CASES if rule in c["expected_rules"])
    # Every case for a rule's category that does not list the rule is an "eligible" example.
    not_fired = Counter(c["expected"] for c in CASES if rule not in c["expected_rules"])
    assert fired >= 5
    assert not_fired["eligible"] >= 5
