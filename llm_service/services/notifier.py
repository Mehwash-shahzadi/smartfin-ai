# services/notifier.py
from utils.hf_client import LLMClient

llm = LLMClient()

async def generate_alert(spending: float, budget: float, goal_progress: float) -> str:
    prompt = f"""
    You are a money coach. Send a short alert.
    Spending this month: ${spending}
    Budget: ${budget}
    Saving goal progress: {goal_progress}%
    
    Write a 2-sentence alert. Be kind but firm. 
    """
    return llm.generate(prompt)