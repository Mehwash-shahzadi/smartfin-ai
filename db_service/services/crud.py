from sqlalchemy.orm import Session
from fastapi import HTTPException
from models.db_models import User, ChatHistory, Expense, Goal, Investment
from pydantic import BaseModel
from typing import List, Optional

# ===========================
# Pydantic models for requests
# ===========================
class UserCreate(BaseModel):
    name: str
    email: str
    password: str
    income: float = 0.0
    expenses: float = 0.0

class ChatCreate(BaseModel):
    user_id: int
    role: str
    content: str

class ExpenseCreate(BaseModel):
    user_id: int
    category: str
    amount: float

class GoalCreate(BaseModel):
    user_id: int
    name: str
    target_amount: float
    months: int

class InvestmentCreate(BaseModel):
    user_id: int
    name: str
    value: float


# ===========================
# CREATE FUNCTIONS
# ===========================
def create_user(db: Session, name: str, email: str, password_hash: str, income: float = 0.0, expenses: float = 0.0) -> User:
    """Create user with hashed password - CORRECTED SIGNATURE"""
    db_user = User(
        name=name,
        email=email,
        password_hash=password_hash,
        income=income,
        expenses=expenses
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def create_chat(db: Session, chat: ChatCreate) -> ChatHistory:
    # Check if user exists before saving chat
    user = db.query(User).filter(User.id == chat.user_id).first()
    if not user:
        raise HTTPException(status_code=400, detail=f"User ID {chat.user_id} does not exist")

    db_chat = ChatHistory(**chat.dict())
    db.add(db_chat)
    db.commit()
    db.refresh(db_chat)
    return db_chat


def create_expense(db: Session, expense: ExpenseCreate) -> Expense:
    db_expense = Expense(**expense.dict())
    db.add(db_expense)
    db.commit()
    db.refresh(db_expense)
    return db_expense


def create_goal(db: Session, goal: GoalCreate) -> Goal:
    db_goal = Goal(**goal.dict())
    db.add(db_goal)
    db.commit()
    db.refresh(db_goal)
    return db_goal


def create_investment(db: Session, inv: InvestmentCreate) -> Investment:
    db_inv = Investment(**inv.dict())
    db.add(db_inv)
    db.commit()
    db.refresh(db_inv)
    return db_inv


# ===========================
# READ FUNCTIONS
# ===========================
def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()

def get_user_by_id(db: Session, user_id: int) -> Optional[User]:
    return db.query(User).filter(User.id == user_id).first()


def get_chats_by_user(db: Session, user_id: int) -> List[ChatHistory]:
    return db.query(ChatHistory).filter(ChatHistory.user_id == user_id).all()


def get_expenses_by_user(db: Session, user_id: int) -> List[Expense]:
    return db.query(Expense).filter(Expense.user_id == user_id).all()


def get_goals_by_user(db: Session, user_id: int) -> List[Goal]:
    return db.query(Goal).filter(Goal.user_id == user_id).all()


def get_investments_by_user(db: Session, user_id: int) -> List[Investment]:
    return db.query(Investment).filter(Investment.user_id == user_id).all()


# ===========================
# UPDATE FUNCTIONS
# ===========================
def update_expense(db: Session, expense_id: int, amount: float = None, category: str = None) -> Expense:
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    if amount is not None:
        expense.amount = amount
    if category is not None:
        expense.category = category
    db.commit()
    db.refresh(expense)
    return expense


def update_goal(db: Session, goal_id: int, target_amount: float = None, current_amount: float = None) -> Goal:
    goal = db.query(Goal).filter(Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    if target_amount is not None:
        goal.target_amount = target_amount
    if current_amount is not None:
        goal.current_amount = current_amount
    db.commit()
    db.refresh(goal)
    return goal


def update_user_profile(db: Session, user_id: int, income: float = None, expenses: float = None) -> User:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    if income is not None:
        user.income = income
    if expenses is not None:
        user.expenses = expenses
    db.commit()
    db.refresh(user)
    return user


# ===========================
# DELETE FUNCTIONS
# ===========================
def delete_expense(db: Session, expense_id: int) -> dict:
    expense = db.query(Expense).filter(Expense.id == expense_id).first()
    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    db.delete(expense)
    db.commit()
    return {"detail": "Expense deleted"}


def delete_goal(db: Session, goal_id: int) -> dict:
    goal = db.query(Goal).filter(Goal.id == goal_id).first()
    if not goal:
        raise HTTPException(status_code=404, detail="Goal not found")
    db.delete(goal)
    db.commit()
    return {"detail": "Goal deleted"}


def delete_user(db: Session, user_id: int) -> dict:
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Delete all related data first (safe delete)
    db.query(ChatHistory).filter(ChatHistory.user_id == user_id).delete()
    db.query(Expense).filter(Expense.user_id == user_id).delete()
    db.query(Goal).filter(Goal.user_id == user_id).delete()
    db.query(Investment).filter(Investment.user_id == user_id).delete()

    db.delete(user)
    db.commit()
    return {"detail": f"User {user_id} and all related data deleted successfully"}