from utils.hf_client import LLMClient

llm = LLMClient()

async def get_advice(query: str, profile: dict = None) -> str:
    if not query:
        return "No query provided."
    
    context = ""
    
    if profile:
        context = f"""
        User Profile:
        - Income: ${profile.get('income', 0)}
        - Expenses: ${profile.get('expenses', 0)}
        - Goal: Save ${profile.get('goal_amount', 0)} in {profile.get('goal_months', 0)} months
        """
    else:
        context = "User profile not provided."
    
    # Improved prompt for better responses
    prompt = f"""
    You are an expert financial adviser. Based on the user's question and financial profile, 
    provide detailed, actionable advice in 3-4 paragraphs.
    
    {context}
    
    User Question: {query}
    
    Provide your professional financial advice with:
    1. Direct answer to their question
    2. Specific recommendations
    3. Action steps they can take
    4. Long-term considerations
    
    Keep your response between 150-250 words.
    """
    
    # Increased token limit for longer responses
    advise = llm.generate(prompt, max_tokens=500)
    return advise