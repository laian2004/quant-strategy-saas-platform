from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class StrategyCreate(BaseModel):
    name: str
    description: Optional[str] = ""
    code: str


class StrategyUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    code: Optional[str] = None


class StrategyResponse(BaseModel):
    id: int
    name: str
    description: str
    code: str
    user_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}
