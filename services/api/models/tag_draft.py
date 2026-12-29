"""Photo tag draft (FR-06, docs/data-contract.md "TagDraft").

A model suggestion is untrusted. Any value that does not pass the Item enums is dropped and left
blank, so a draft can never carry a tag outside them, whatever the photo or the model said.
"""

from collections.abc import Hashable
from functools import cache
from typing import Any, Self, cast
from uuid import UUID

from pydantic import StrictBool, TypeAdapter, ValidationError, model_validator

from ._base import FitCheckModel
from ._types import Formality, NonEmptyStr, ObjectKey, SemVer, UtcDatetime, Warmth
from .enums import (
    LENGTH_CATEGORIES,
    SLEEVE_CATEGORIES,
    SUBCATEGORIES,
    Category,
    Length,
    Pattern,
    Sleeve,
    Subcategory,
)
from .item import ColorList


@cache
def _adapter(annotation: Any) -> TypeAdapter[Any]:
    return TypeAdapter(annotation)


class TagSuggestions(FitCheckModel):
    category: Category | None
    subcategory: Subcategory | None
    sleeve: Sleeve | None
    length: Length | None
    colors: ColorList | None
    pattern: Pattern | None
    warmth: Warmth | None
    formality: Formality | None
    waterproof: StrictBool | None

    @model_validator(mode="before")
    @classmethod
    def _drop_what_fails_the_enums(cls, data: Any) -> Any:
        if not isinstance(data, dict):
            return data
        cleaned: dict[str, Any] = {}
        for name, field in cls.model_fields.items():
            value = data.get(name)
            if value is None:
                cleaned[name] = None
                continue
            try:
                cleaned[name] = _adapter(cast(Hashable, field.annotation)).validate_python(value)
            except ValidationError:
                cleaned[name] = None
        category = cleaned["category"]
        if category is not None:
            if cleaned["subcategory"] not in (None, *SUBCATEGORIES[category]):
                cleaned["subcategory"] = None
            if category not in SLEEVE_CATEGORIES:
                cleaned["sleeve"] = None
            if category not in LENGTH_CATEGORIES:
                cleaned["length"] = None
        # Keys the model does not know are kept so that extra="forbid" rejects them.
        cleaned.update({k: v for k, v in data.items() if k not in cls.model_fields})
        return cleaned


class TagDraft(FitCheckModel):
    draft_id: UUID
    user_id: UUID
    photo_key: ObjectKey
    suggestions: TagSuggestions
    model: NonEmptyStr
    prompt_version: SemVer
    created_at: UtcDatetime
    expires_at: UtcDatetime

    @model_validator(mode="after")
    def _expires_after_creation(self) -> Self:
        if self.expires_at <= self.created_at:
            raise ValueError("expires_at must be later than created_at")
        return self
