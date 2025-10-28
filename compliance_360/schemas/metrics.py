from pydantic import BaseModel, Field
from typing import Optional

class CardMetrics(BaseModel):
    total: Optional[int] = Field(default = 0)
    trend_direction:str = Field(default = "neutral")
    trend_value:Optional[float] = Field(default = 0.0)

class ComplianceCardMetrics(BaseModel):
    overall: CardMetrics
    resolved: CardMetrics
    pending_review: CardMetrics