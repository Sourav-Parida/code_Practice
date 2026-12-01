from typing import Literal
from pydantic import BaseModel, Field


class Classification(BaseModel):
    category: Literal["Claim", "Policy", "Premium", "Renewal", "Other"]
    confidence: float = Field(ge=0, le=1, description="Model-estimated confidence, not a calibrated probability")
    reason: str = Field(min_length=1, description="Short explanation")
