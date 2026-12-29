"""One row of the rules table (FR-07, docs/data-contract.md "Rule").

Thresholds live in `services/api/rules/rules_table.yaml`, never in code; `params` carries them.
"""

from typing import Annotated, Self

from pydantic import AfterValidator, Field, JsonValue, model_validator

from ._base import FitCheckModel
from ._types import NonEmptyStr, RuleId, ensure_unique
from .enums import Category, RuleBasis, RuleKind, RuleSource


class Rule(FitCheckModel):
    rule_id: RuleId
    source: RuleSource
    kind: RuleKind
    applies_to: Annotated[list[Category], Field(min_length=1), AfterValidator(ensure_unique)]
    params: dict[str, JsonValue]
    basis: RuleBasis
    reason_template: NonEmptyStr

    @model_validator(mode="after")
    def _noop(self) -> Self:  # keeps the class easy to extend with per-kind param checks (1.5)
        return self
