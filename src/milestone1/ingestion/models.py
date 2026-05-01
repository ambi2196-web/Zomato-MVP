from pydantic import BaseModel, field_validator
from typing import List, Optional
import pandas as pd


class Restaurant(BaseModel):
    name: str
    location: Optional[str] = None
    cuisines: List[str]
    cost: Optional[float] = None
    rating: Optional[float] = None
    
    @field_validator('rating', mode='before')
    @classmethod
    def parse_rating(cls, v):
        if pd.isna(v) if 'pd' in globals() else v is None: # handle pandas NaN
            return None
        if v is None:
            return None
        try:
            if isinstance(v, str):
                v = v.split('/')[0].strip()
                if not v or v.upper() in ['NEW', '-', 'OPENING SOON', 'NAN']:
                    return None
            if isinstance(v, float) and str(v) == 'nan':
                return None
            return float(v)
        except (ValueError, TypeError):
            return None
            
    @field_validator('cost', mode='before')
    @classmethod
    def parse_cost(cls, v):
        if v is None:
            return None
        try:
            if isinstance(v, str):
                v = v.replace(',', '').replace('₹', '').replace('$', '').strip()
                if not v or v.upper() == 'NAN':
                    return None
            if isinstance(v, float) and str(v) == 'nan':
                return None
            return float(v)
        except (ValueError, TypeError):
            return None

    @field_validator('cuisines', mode='before')
    @classmethod
    def parse_cuisines(cls, v):
        if v is None:
            return []
        if isinstance(v, float) and str(v) == 'nan':
            return []
        if isinstance(v, str):
            if v.upper() == 'NAN':
                return []
            return [c.strip() for c in v.split(',') if c.strip()]
        if isinstance(v, list):
            return v
        return []
