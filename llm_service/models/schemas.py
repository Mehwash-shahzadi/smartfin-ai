from pydantic import BaseModel
from typing import Optional, Dict

class AdviceRequest(BaseModel):
    user_query: str
    user_profile: Optional[Dict] = None  # income, expenses, goals

class AdviceResponse(BaseModel):
    advice: str
    model_used: str
    confidence: str = "AI-generated"

class PlanRequest(BaseModel):
    goal: str
    income: float
    expenses: float
    months: int

class TrackerRequest(BaseModel):
    expenses: Dict[str, float]

class AlertRequest(BaseModel):
    spending: float
    budget: float
    goal_progress: float