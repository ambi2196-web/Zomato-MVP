from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator

class BudgetBand(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"

class UserPreferences(BaseModel):
    location: Optional[str] = None
    budget_band: Optional[BudgetBand] = None
    cuisines: List[str] = Field(default_factory=list)
    min_rating: Optional[float] = None

    @field_validator('min_rating')
    @classmethod
    def check_rating(cls, v):
        if v is not None:
            if v < 0.0 or v > 5.0:
                raise ValueError("Rating must be between 0.0 and 5.0")
        return v
