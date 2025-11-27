from sqlalchemy.orm import Session
from services.crud import get_chats_by_user, get_expenses_by_user
from models.db_models import ChatHistory, Expense

def fetch_chat_history(db: Session, user_id: int, limit: int = 50) -> list[dict]:
    chats = get_chats_by_user(db, user_id)[-limit:]  # Last N chats
    return [{"id": c.id, "role": c.role, "content": c.content, "timestamp": c.timestamp} for c in chats]

def fetch_expense_summary(db: Session, user_id: int) -> dict:
    expenses = get_expenses_by_user(db, user_id)
    total = sum(e.amount for e in expenses)
    categories = {}
    for e in expenses:
        categories[e.category] = categories.get(e.category, 0) + e.amount
    return {"total": total, "by_category": categories}