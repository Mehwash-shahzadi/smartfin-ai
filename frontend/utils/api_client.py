import httpx
import os
from dotenv import load_dotenv
import streamlit as st

load_dotenv()

GATEWAY_URL = os.getenv("GATEWAY_URL", "http://localhost:8000")

class APIClient:
    def __init__(self):
        self.base_url = GATEWAY_URL
        self.timeout = 30.0
    
    def get_headers(self):
        '''Get the saved JWT token from Streamlit's session (stored after login)'''
        token = st.session_state.get("token")
        #If the token exists, include it in the request headers as Authorization
        # This header is sent with EVERY request that needs authentication
        # It tells the backend who the current user is (for secure access)
        if token:
            return {"Authorization": f"Bearer {token}"}
        return {}
    
    def register(self, name: str, email: str, password: str, income: float = 0.0, expenses: float = 0.0):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/auth/register",
                json={
                    "name": name,
                    "email": email,
                    "password": password,
                    "income": income,
                    "expenses": expenses
                }
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def login(self, email: str, password: str):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/auth/login",
                json={"email": email, "password": password}
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def get_advice(self, query: str, user_profile: dict = None):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/llm/advise",
                json={"user_query": query, "user_profile": user_profile},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def create_plan(self, goal: str, income: float, expenses: float, months: int):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/llm/plan",
                json={"goal": goal, "income": income, "expenses": expenses, "months": months},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def track_expenses(self, expenses: dict):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/llm/track",
                json={"expenses": expenses},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def get_alert(self, spending: float, budget: float, goal_progress: float):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/llm/alert",
                json={"spending": spending, "budget": budget, "goal_progress": goal_progress},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def add_expense(self, category: str, amount: float):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/db/expenses",
                json={"category": category, "amount": amount},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def get_expenses(self):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(
                f"{self.base_url}/db/expenses",
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else []
        
    def update_expense(self, expense_id: int, amount: float = None, category: str = None):
        """Update an expense"""
        with httpx.Client(timeout=self.timeout) as client:
            data = {}
            if amount is not None:
                data["amount"] = amount
            if category is not None:
                data["category"] = category
            response = client.put(
                f"{self.base_url}/db/expenses/{expense_id}",
                json=data,
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}

    def delete_expense(self, expense_id: int):
        """Delete an expense"""
        with httpx.Client(timeout=self.timeout) as client:
            response = client.delete(
                f"{self.base_url}/db/expenses/{expense_id}",
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def get_expense_summary(self):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(
                f"{self.base_url}/db/expenses/summary",
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"total": 0, "by_category": {}}
    
    def add_goal(self, name: str, target_amount: float, months: int):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/db/goals",
                json={"name": name, "target_amount": target_amount, "months": months},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def get_goals(self):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(
                f"{self.base_url}/db/goals",
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else []
    
    def add_investment(self, name: str, value: float):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/db/investments",
                json={"name": name, "value": value},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def get_investments(self):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(
                f"{self.base_url}/db/investments",
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else []
    
    def save_chat(self, role: str, content: str):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(
                f"{self.base_url}/db/chat",
                json={"role": role, "content": content},
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else {"error": response.text}
    
    def get_chat_history(self, limit: int = 50):
        with httpx.Client(timeout=self.timeout) as client:
            response = client.get(
                f"{self.base_url}/db/chat?limit={limit}",
                headers=self.get_headers()
            )
            return response.json() if response.status_code == 200 else []
