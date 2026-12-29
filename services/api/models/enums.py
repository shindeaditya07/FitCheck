"""Closed enums from docs/data-contract.md. A value outside a set is a validation error.

Names describe garments and situations, never wearers (NFR-06).
"""

from enum import StrEnum


class Category(StrEnum):
    TOP = "top"
    BOTTOM = "bottom"
    ONE_PIECE = "one_piece"
    OUTER = "outer"
    FOOTWEAR = "footwear"


class Subcategory(StrEnum):
    # top
    T_SHIRT = "t_shirt"
    TANK = "tank"
    POLO = "polo"
    SHIRT = "shirt"
    KNIT_TOP = "knit_top"
    SWEATER = "sweater"
    SWEATSHIRT = "sweatshirt"
    HOODIE = "hoodie"
    OTHER_TOP = "other_top"
    # bottom
    JEANS = "jeans"
    TROUSERS = "trousers"
    CHINOS = "chinos"
    JOGGERS = "joggers"
    LEGGINGS = "leggings"
    SHORTS = "shorts"
    SKIRT = "skirt"
    OTHER_BOTTOM = "other_bottom"
    # one_piece
    DRESS = "dress"
    JUMPSUIT = "jumpsuit"
    OVERALLS = "overalls"
    OTHER_ONE_PIECE = "other_one_piece"
    # outer
    JACKET = "jacket"
    COAT = "coat"
    RAINCOAT = "raincoat"
    BLAZER = "blazer"
    CARDIGAN = "cardigan"
    VEST = "vest"
    OTHER_OUTER = "other_outer"
    # footwear
    SNEAKERS = "sneakers"
    BOOTS = "boots"
    DRESS_SHOES = "dress_shoes"
    LOAFERS = "loafers"
    SANDALS = "sandals"
    HEELED_SHOES = "heeled_shoes"
    OTHER_FOOTWEAR = "other_footwear"


S = Subcategory
SUBCATEGORIES: dict[Category, frozenset[Subcategory]] = {
    Category.TOP: frozenset(
        {
            S.T_SHIRT,
            S.TANK,
            S.POLO,
            S.SHIRT,
            S.KNIT_TOP,
            S.SWEATER,
            S.SWEATSHIRT,
            S.HOODIE,
            S.OTHER_TOP,
        }
    ),
    Category.BOTTOM: frozenset(
        {S.JEANS, S.TROUSERS, S.CHINOS, S.JOGGERS, S.LEGGINGS, S.SHORTS, S.SKIRT, S.OTHER_BOTTOM}
    ),
    Category.ONE_PIECE: frozenset({S.DRESS, S.JUMPSUIT, S.OVERALLS, S.OTHER_ONE_PIECE}),
    Category.OUTER: frozenset(
        {S.JACKET, S.COAT, S.RAINCOAT, S.BLAZER, S.CARDIGAN, S.VEST, S.OTHER_OUTER}
    ),
    Category.FOOTWEAR: frozenset(
        {S.SNEAKERS, S.BOOTS, S.DRESS_SHOES, S.LOAFERS, S.SANDALS, S.HEELED_SHOES, S.OTHER_FOOTWEAR}
    ),
}

# Item.sleeve is required for these categories and null for the rest; likewise Item.length (A1).
SLEEVE_CATEGORIES = frozenset({Category.TOP, Category.ONE_PIECE})
LENGTH_CATEGORIES = frozenset({Category.BOTTOM, Category.ONE_PIECE})


class Sleeve(StrEnum):
    SLEEVELESS = "sleeveless"
    SHORT = "short"
    LONG = "long"


class Length(StrEnum):
    SHORT = "short"
    KNEE = "knee"
    LONG = "long"


class Color(StrEnum):
    BLACK = "black"
    WHITE = "white"
    GREY = "grey"
    NAVY = "navy"
    BLUE = "blue"
    GREEN = "green"
    RED = "red"
    PINK = "pink"
    PURPLE = "purple"
    YELLOW = "yellow"
    ORANGE = "orange"
    BROWN = "brown"
    BEIGE = "beige"
    MULTI = "multi"


class Pattern(StrEnum):
    SOLID = "solid"
    STRIPE = "stripe"
    CHECK = "check"
    FLORAL = "floral"
    PRINT = "print"
    OTHER = "other"


class TagSource(StrEnum):
    MANUAL = "manual"
    MODEL = "model"


class FieldSource(StrEnum):
    CONFIRMED = "confirmed"
    CORRECTED = "corrected"


class Occasion(StrEnum):
    OFFICE = "office"
    CASUAL = "casual"
    DATE = "date"
    OUTDOOR_EVENT = "outdoor_event"


class TimeWindow(StrEnum):
    """Decided in OQ-26 (2026-12-22): replaces now, today and tomorrow."""

    MORNING = "morning"
    AFTERNOON = "afternoon"
    EVENING = "evening"
    NIGHT = "night"


class WeatherSource(StrEnum):
    LIVE = "live"
    LAST_SUCCESS = "last_success"


class Band(StrEnum):
    """Personal feels-like band identifiers (spec.md 9.2); thresholds live in rules_table.yaml."""

    B1 = "B1"
    B2 = "B2"
    B3 = "B3"
    B4 = "B4"
    B5 = "B5"
    B6 = "B6"


class RuleSource(StrEnum):
    BRD = "brd"
    PROPOSED = "proposed"


class RuleKind(StrEnum):
    ATTRIBUTE_THRESHOLD = "attribute_threshold"
    WARMTH_RANGE = "warmth_range"
    REQUIRED_SLOT = "required_slot"
    FORMALITY_RANGE = "formality_range"
    MISSING_ATTRIBUTE = "missing_attribute"


class RuleBasis(StrEnum):
    PERSONAL_FEELS_LIKE = "personal_feels_like"
    RAW_FORECAST = "raw_forecast"
    OCCASION = "occasion"
    ITEM = "item"


class RankingSource(StrEnum):
    RULES_ONLY = "rules_only"
    MODEL = "model"
    RULES_FALLBACK = "rules_fallback"


class ReasonSource(StrEnum):
    MODEL = "model"
    TEMPLATE = "template"


class RainWindTolerance(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Rating(StrEnum):
    TOO_COLD = "too_cold"
    JUST_RIGHT = "just_right"
    TOO_WARM = "too_warm"


class OffsetCause(StrEnum):
    SETUP = "setup"
    FEEDBACK = "feedback"
    MANUAL_RESET = "manual_reset"


class ModelPurpose(StrEnum):
    RANK = "rank"
    TAG_PHOTO = "tag_photo"


class ModelOutcome(StrEnum):
    OK = "ok"
    TIMEOUT = "timeout"
    PROVIDER_ERROR = "provider_error"
    VALIDATION_FAILED = "validation_failed"
    OVER_BUDGET = "over_budget"


class GapHorizon(StrEnum):
    THIS_WEEK = "this_week"
    BEYOND_THIS_WEEK = "beyond_this_week"
