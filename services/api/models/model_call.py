"""One record per model call (DR-03, docs/data-contract.md "ModelCall").

No prompt text, item content or photo bytes are stored here: the model rejects extra fields.
"""

from uuid import UUID

from ._base import FitCheckModel
from ._types import NonEmptyStr, NonNegativeFloat, NonNegativeInt, SemVer, UtcDatetime
from .enums import ModelOutcome, ModelPurpose


class ModelCall(FitCheckModel):
    call_id: UUID
    purpose: ModelPurpose
    model: NonEmptyStr
    prompt_version: SemVer
    prompt_hash: NonEmptyStr
    input_tokens: NonNegativeInt
    output_tokens: NonNegativeInt
    latency_ms: NonNegativeInt
    cost_inr: NonNegativeFloat  # prices come from config
    outcome: ModelOutcome
    created_at: UtcDatetime
