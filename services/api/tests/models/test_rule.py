"""Rule table rows (FR-07, data-contract.md Rule)."""

from collections.abc import Callable
from typing import Any

import pytest
from pydantic import ValidationError

from services.api.models import Rule

Builder = Callable[..., dict[str, Any]]

pytestmark = pytest.mark.req("FR-07")


def test_valid_rule_loads(rule: Builder) -> None:
    loaded = Rule.model_validate(rule())
    assert loaded.rule_id == "ELIG-01"
    assert loaded.params["feels_min_below_c"] == 18


@pytest.mark.parametrize("rule_id", ["ELIG-1", "ELIG-001", "elig-01", "RULE-01", ""])
def test_rule_id_format(rule: Builder, rule_id: str) -> None:
    with pytest.raises(ValidationError):
        Rule.model_validate(rule(rule_id=rule_id))


@pytest.mark.parametrize("applies_to", [[], ["top", "top"], ["hat"]])
def test_applies_to_is_a_non_empty_set_of_categories(rule: Builder, applies_to: list[str]) -> None:
    with pytest.raises(ValidationError):
        Rule.model_validate(rule(applies_to=applies_to))


@pytest.mark.parametrize(
    "override",
    [{"source": "guess"}, {"kind": "vibes"}, {"basis": "mood"}, {"reason_template": ""}],
)
def test_closed_enums_and_template(rule: Builder, override: dict[str, Any]) -> None:
    with pytest.raises(ValidationError):
        Rule.model_validate(rule(**override))
