from pydantic import BaseModel
from typing import Optional,Dict

class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str  # Plain password
    income: float = 0.0
    expenses: float = 0.0

class LoginRequest(BaseModel):
    email: str
    password: str  # Plain password

class AdviceRequest(BaseModel):
    user_query: str
    user_profile: Optional[Dict] = None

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

class ChatRequest(BaseModel):
    role: str
    content: str

class ExpenseRequest(BaseModel):
    category: str
    amount: float

class GoalRequest(BaseModel):
    name: str
    target_amount: float
    months: int

class InvestmentRequest(BaseModel):
    name: str
    value: float