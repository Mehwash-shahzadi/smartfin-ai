# services/tracker.py
from utils.hf_client import LLMClient

llm = LLMClient()

async def analyze_expenses(expenses: dict[str, float]) -> str:
    # expenses = {"food": 400, "rent": 1200, ...}
    total = sum(expenses.values())
    breakdown = "\n".join([f"- {k}: ${v}" for k, v in expenses.items()])
    
    prompt = f"""
    Analyze this spending:
    {breakdown}
    Total: ${total}
    
    Say:
    1. Biggest expense
    2. One way to save $100
    3. Are they on track for saving?
    Be honest and direct.
    """
    return llm.generate(prompt)