"""Base class for every FitCheck model."""

from pydantic import BaseModel, ConfigDict


class FitCheckModel(BaseModel):
    """Unknown fields are rejected (AGENTS.md); assignments are validated like construction."""

    model_config = ConfigDict(extra="forbid", validate_assignment=True)
