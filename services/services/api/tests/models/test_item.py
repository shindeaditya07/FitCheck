"""Item (FR-05, data-contract.md Item): shape rules the rules engine relies on (FR-07)."""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from services.api.models import Item, ItemAttributes
from services.api.models.enums import SUBCATEGORIES, Category

Builder = Callable[..., dict[str, Any]]

pytestmark = pytest.mark.req("FR-05")

DATASET = Path(__file__).resolve().parents[4] / "evals" / "datasets" / "rules_cases.jsonl"


def test_valid_item_loads(item: Builder) -> None:
    assert Item.model_validate(item()).tag_source == "manual"


@pytest.mark.parametrize(
    ("category", "sleeve", "length"),
    [
        ("top", "long", None),
        ("bottom", None, "long"),
        ("one_piece", "sleeveless", "knee"),
        ("outer", None, None),
        ("footwear", None, None),
    ],
)
def test_every_category_accepts_its_own_subcategories(
    item_attrs: Builder, category: str, sleeve: str | None, length: str | None
) -> None:
    for subcategory in SUBCATEGORIES[Category(category)]:
        ItemAttributes.model_validate(
            item_attrs(category=category, subcategory=subcategory, sleeve=sleeve, length=length)
        )


def test_subcategory_from_another_category_is_rejected(item_attrs: Builder) -> None:
    with pytest.raises(ValidationError, match="does not belong"):
        ItemAttributes.model_validate(item_attrs(subcategory="jeans"))


@pytest.mark.parametrize("category", ["top", "one_piece"])
def test_sleeve_is_required_for_top_and_one_piece(item_attrs: Builder, category: str) -> None:
    sub = "t_shirt" if category == "top" else "dress"
    with pytest.raises(ValidationError, match="sleeve is required"):
        ItemAttributes.model_validate(
            item_attrs(category=category, subcategory=sub, sleeve=None, length="knee")
        )


def test_sleeve_must_be_null_elsewhere(item_attrs: Builder) -> None:
    with pytest.raises(ValidationError, match="sleeve must be null"):
        ItemAttributes.model_validate(
            item_attrs(category="bottom", subcategory="jeans", sleeve="long", length="long")
        )


@pytest.mark.parametrize(
    ("category", "subcategory", "sleeve"),
    [("bottom", "jeans", None), ("one_piece", "dress", "short")],
)
def test_length_is_required_for_bottom_and_one_piece(
    item_attrs: Builder, category: str, subcategory: str, sleeve: str | None
) -> None:
    with pytest.raises(ValidationError, match="length is required"):
        ItemAttributes.model_validate(
            item_attrs(category=category, subcategory=subcategory, sleeve=sleeve, length=None)
        )


def test_length_must_be_null_on_a_top(item_attrs: Builder) -> None:
    with pytest.raises(ValidationError, match="length must be null"):
        ItemAttributes.model_validate(item_attrs(length="long"))


def test_nullable_fields_must_be_present(item_attrs: Builder) -> None:
    payload = item_attrs()
    del payload["length"]
    with pytest.raises(ValidationError, match="length"):
        ItemAttributes.model_validate(payload)


@pytest.mark.parametrize("colors", [[], ["red", "blue", "green", "pink"], ["red", "red"]])
def test_colors_need_one_to_three_distinct_values(item_attrs: Builder, colors: list[str]) -> None:
    with pytest.raises(ValidationError):
        ItemAttributes.model_validate(item_attrs(colors=colors))


def test_colors_outside_the_enum_are_rejected(item_attrs: Builder) -> None:
    with pytest.raises(ValidationError):
        ItemAttributes.model_validate(item_attrs(colors=["teal"]))


@pytest.mark.parametrize("field", ["warmth", "formality"])
@pytest.mark.parametrize("value", [0, 6, -1])
def test_warmth_and_formality_run_from_1_to_5(item_attrs: Builder, field: str, value: int) -> None:
    with pytest.raises(ValidationError):
        ItemAttributes.model_validate(item_attrs(**{field: value}))


def test_unknown_fields_are_rejected(item: Builder) -> None:
    with pytest.raises(ValidationError, match="extra"):
        Item.model_validate(item(gender="x"))


def test_name_is_at_most_60_characters(item: Builder) -> None:
    Item.model_validate(item(name="a" * 60))
    with pytest.raises(ValidationError):
        Item.model_validate(item(name="a" * 61))


@pytest.mark.parametrize(
    "key", ["https://bucket.example.com/a.jpg", "/abs/path.jpg", "k.jpg?X-Amz-Signature=abc"]
)
def test_photo_key_is_an_object_key_never_a_url(item: Builder, key: str) -> None:
    with pytest.raises(ValidationError):
        Item.model_validate(item(photo_key=key))


def test_manual_items_have_no_field_sources(item: Builder) -> None:
    with pytest.raises(ValidationError, match="field_sources"):
        Item.model_validate(item(field_sources={"category": "confirmed"}))


def test_model_items_record_where_each_field_came_from(item: Builder) -> None:
    ok = item(tag_source="model", field_sources={"category": "confirmed", "pattern": "corrected"})
    assert Item.model_validate(ok).field_sources == {
        "category": "confirmed",
        "pattern": "corrected",
    }
    with pytest.raises(ValidationError, match="field_sources"):
        Item.model_validate(item(tag_source="model", field_sources=None))
    with pytest.raises(ValidationError, match="unknown field"):
        Item.model_validate(item(tag_source="model", field_sources={"colour": "confirmed"}))
    with pytest.raises(ValidationError):
        Item.model_validate(item(tag_source="model", field_sources={"category": "guessed"}))


def test_updated_at_cannot_precede_created_at(item: Builder) -> None:
    with pytest.raises(ValidationError, match="updated_at"):
        Item.model_validate(
            item(created_at="2026-12-26T10:00:00Z", updated_at="2026-12-26T09:00:00Z")
        )


@pytest.mark.req("FR-07")
def test_every_item_in_the_authored_rules_cases_loads() -> None:
    """Aditya's rules_cases.jsonl items must pass the item model, unless a case is about ELIG-08."""
    rows: list[dict[str, Any]] = [
        json.loads(line) for line in DATASET.read_text("utf-8").splitlines() if line
    ]
    assert rows, "no rules cases found"
    for row in rows:
        if "ELIG-08" in row["expected_rules"]:
            continue
        try:
            ItemAttributes.model_validate(row["item"])
        except ValidationError as error:  # pragma: no cover - only on a bad case
            pytest.fail(f"{row['id']}: {error}")
