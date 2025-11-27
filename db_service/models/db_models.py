from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from utils.db_client import Base
from datetime import datetime

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    email = Column(String, unique=True, index=True)
    password_hash = Column(String)  # ADD THIS LINE
    income = Column(Float, default=0.0)
    expenses = Column(Float, default=0.0)

    # Relationships
    chats = relationship("ChatHistory", back_populates="user", cascade="all, delete-orphan")
    expenses_list = relationship("Expense", back_populates="user", cascade="all, delete-orphan")
    goals = relationship("Goal", back_populates="user", cascade="all, delete-orphan")
    investments = relationship("Investment", back_populates="user", cascade="all, delete-orphan")

class ChatHistory(Base):
    __tablename__ = "chat_history"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    role = Column(String)  # "user" or "assistant"
    content = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="chats")

class Expense(Base):
    __tablename__ = "expenses"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    category = Column(String)  # e.g., "food", "rent"
    amount = Column(Float)
    date = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="expenses_list")

class Goal(Base):
    __tablename__ = "goals"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)  # e.g., "Save for car"
    target_amount = Column(Float)
    current_amount = Column(Float, default=0.0)
    months = Column(Integer, default=12)
    user = relationship("User", back_populates="goals")

class Investment(Base):
    __tablename__ = "investments"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    name = Column(String)  # e.g., "AAPL stock"
    value = Column(Float)
    date = Column(DateTime, default=datetime.utcnow)
    user = relationship("User", back_populates="investments")