"""Pydantic models that match docs/data-contract.md field for field (one file per entity)."""

from .city import City
from .comfort import ComfortOffsetHistory
from .feedback import Feedback
from .gap import Gap
from .item import Item, ItemAttributes
from .model_call import ModelCall
from .recommendation import Exclusion, Outfit, Recommendation
from .rule import Rule
from .style import StyleProfile, StyleSeedCard, StyleSeedItem
from .tag_draft import TagDraft, TagSuggestions
from .user import ComfortAnswers, User
from .weather import WeatherHour, WeatherSnapshot, WeatherSummary

__all__ = [
    "City",
    "ComfortAnswers",
    "ComfortOffsetHistory",
    "Exclusion",
    "Feedback",
    "Gap",
    "Item",
    "ItemAttributes",
    "ModelCall",
    "Outfit",
    "Recommendation",
    "Rule",
    "StyleProfile",
    "StyleSeedCard",
    "StyleSeedItem",
    "TagDraft",
    "TagSuggestions",
    "User",
    "WeatherHour",
    "WeatherSnapshot",
    "WeatherSummary",
]
