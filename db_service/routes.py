from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from utils.db_client import get_db
from services.crud import (
    create_user, create_chat, create_expense, create_goal, create_investment,
    get_user_by_email, get_user_by_id, get_chats_by_user, get_expenses_by_user, 
    get_goals_by_user, get_investments_by_user,
    update_expense, update_goal, update_user_profile,
    delete_expense, delete_goal, delete_user
)
from services.fetcher import fetch_chat_history, fetch_expense_summary
from pydantic import BaseModel

router = APIRouter()

# ===========================
# Request Models
# ===========================
class UserRequest(BaseModel):
    name: str
    email: str
    # password: str
    password_hash: str
    income: float = 0.0
    expenses: float = 0.0

class UserLoginRequest(BaseModel):
    email: str
    password: str

class ChatRequest(BaseModel):
    user_id: int
    role: str
    content: str

class ExpenseRequest(BaseModel):
    user_id: int
    category: str
    amount: float

class GoalRequest(BaseModel):
    user_id: int
    name: str
    target_amount: float
    months: int

class InvestmentRequest(BaseModel):
    user_id: int
    name: str
    value: float

class ExpenseUpdate(BaseModel):
    amount: float = None
    category: str = None

class GoalUpdate(BaseModel):
    target_amount: float = None
    current_amount: float = None

class UserProfileUpdate(BaseModel):
    income: float = None
    expenses: float = None


# ===========================
# CREATE ROUTES
# ===========================
@router.post("/users/")
def create_new_user(user: UserRequest, db: Session = Depends(get_db)):
    """Create user with hashed password"""
    db_user = get_user_by_email(db, user.email)
    if db_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Call create_user with individual parameters
    new_user = create_user(
        db=db,
        name=user.name,
        email=user.email,
        password_hash=user.password_hash,
        income=user.income,
        expenses=user.expenses
    )
    
    return {
        "id": new_user.id,
        "name": new_user.name,
        "email": new_user.email,
        "income": new_user.income,
        "expenses": new_user.expenses
    }

@router.post("/users/login")
def login_user(request: UserLoginRequest, db: Session = Depends(get_db)):
    """Return user with password hash for verification"""
    user = get_user_by_email(db, request.email)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "password_hash": user.password_hash,
        "income": user.income,
        "expenses": user.expenses
    }

@router.post("/chat_history/")
def save_chat(chat: ChatRequest, db: Session = Depends(get_db)):
    return create_chat(db, chat)

@router.post("/expenses/")
def add_expense(expense: ExpenseRequest, db: Session = Depends(get_db)):
    return create_expense(db, expense)

@router.post("/goals/")
def add_goal(goal: GoalRequest, db: Session = Depends(get_db)):
    return create_goal(db, goal)

@router.post("/investments/")
def add_investment(inv: InvestmentRequest, db: Session = Depends(get_db)):
    return create_investment(db, inv)


# ===========================
# READ ROUTES
# ===========================
@router.get("/users/{user_id}")
def get_user(user_id: int, db: Session = Depends(get_db)):
    user = get_user_by_id(db, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "income": user.income,
        "expenses": user.expenses
    }

@router.get("/chat_history/{user_id}")
def get_chat_history(user_id: int, limit: int = 50, db: Session = Depends(get_db)):
    return fetch_chat_history(db, user_id, limit)

@router.get("/expenses/{user_id}")
def get_user_expenses(user_id: int, db: Session = Depends(get_db)):
    return get_expenses_by_user(db, user_id)

@router.get("/expenses/{user_id}/summary")
def get_expense_summary(user_id: int, db: Session = Depends(get_db)):
    return fetch_expense_summary(db, user_id)

@router.get("/goals/{user_id}")
def get_user_goals(user_id: int, db: Session = Depends(get_db)):
    return get_goals_by_user(db, user_id)

@router.get("/investments/{user_id}")
def get_user_investments(user_id: int, db: Session = Depends(get_db)):
    return get_investments_by_user(db, user_id)


# ===========================
# UPDATE ROUTES
# ===========================
@router.put("/expenses/{expense_id}")
def update_expense_route(expense_id: int, update: ExpenseUpdate, db: Session = Depends(get_db)):
    return update_expense(db, expense_id, update.amount, update.category)

@router.put("/goals/{goal_id}")
def update_goal_route(goal_id: int, update: GoalUpdate, db: Session = Depends(get_db)):
    return update_goal(db, goal_id, update.target_amount, update.current_amount)

@router.put("/users/{user_id}/profile")
def update_user_route(user_id: int, update: UserProfileUpdate, db: Session = Depends(get_db)):
    return update_user_profile(db, user_id, update.income, update.expenses)


# ===========================
# DELETE ROUTES
# ===========================
@router.delete("/expenses/{expense_id}")
def delete_expense_route(expense_id: int, db: Session = Depends(get_db)):
    return delete_expense(db, expense_id)

@router.delete("/goals/{goal_id}")
def delete_goal_route(goal_id: int, db: Session = Depends(get_db)):
    return delete_goal(db, goal_id)

@router.delete("/users/{user_id}")
def delete_user_route(user_id: int, db: Session = Depends(get_db)):
    return delete_user(db, user_id)