# services/planner.py
from utils.hf_client import LLMClient
from typing import Dict

llm = LLMClient()

async def create_financial_plan(goal: str, income: float, expenses: float, months: int) -> str:
    prompt = f"""
    You are a financial planner. Create a simple, realistic plan.
    Goal: {goal}
    Monthly Income: ${income}
    Current Expenses: ${expenses}
    Timeframe: {months} months
    
    Give:
    1. Monthly savings needed
    2. 3 ways to reduce expenses
    3. One investment idea
    Keep it under 5 sentences.
    """
    return llm.generate(prompt)



