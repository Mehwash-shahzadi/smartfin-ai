from fastapi import APIRouter, Depends, HTTPException
from middleware.auth import get_current_user, create_token, hash_password, verify_password
from utils.proxy_client import get_proxy_client, ProxyClient
from pydantic import BaseModel
from typing import Optional, Dict

router = APIRouter()

# ===========================
# AUTH ROUTES
# ===========================
class RegisterRequest(BaseModel):
    name: str
    email: str
    password: str
    income: float = 0.0
    expenses: float = 0.0

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/auth/register")
async def register(req: RegisterRequest, proxy: ProxyClient = Depends(get_proxy_client)):
    """Register new user with password hashing"""
    password_hash = hash_password(req.password)
    
    result = await proxy.proxy_to_db(
        "/users/", 
        "POST", 
        {
            "name": req.name,
            "email": req.email,
            "password": req.password,
            "password_hash": password_hash,
            "income": req.income,
            "expenses": req.expenses
        }
    )
    
    if "error" in result or "detail" in result:
        raise HTTPException(status_code=400, detail=result.get("detail", result.get("error")))
    
    token = create_token(result["id"], result["email"])
    return {
        "user": {
            "id": result["id"],
            "name": result["name"],
            "email": result["email"],
            "income": result.get("income", 0.0),
            "expenses": result.get("expenses", 0.0)
        },
        "token": token,
        "token_type": "bearer"
    }

@router.post("/auth/login")
async def login(req: LoginRequest, proxy: ProxyClient = Depends(get_proxy_client)):
    """Login with email and password"""
    result = await proxy.proxy_to_db(
        "/users/login",
        "POST",
        {"email": req.email, "password": req.password}
    )
    
    if "error" in result or "detail" in result:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    if not verify_password(req.password, result["password_hash"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    token = create_token(result["id"], result["email"])
    return {
        "user": {
            "id": result["id"],
            "name": result["name"],
            "email": result["email"],
            "income": result.get("income", 0.0),
            "expenses": result.get("expenses", 0.0)
        },
        "token": token,
        "token_type": "bearer"
    }


# ===========================
# LLM SERVICE PROXIES (Protected)
# ===========================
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

@router.post("/llm/advise")
async def get_advice(
    req: AdviceRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Get financial advice from LLM"""
    result = await proxy.proxy_to_llm("/advise", "POST", req.dict())
    return result

@router.post("/llm/plan")
async def create_plan(
    req: PlanRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Create financial plan"""
    result = await proxy.proxy_to_llm("/plan", "POST", req.dict())
    return result

@router.post("/llm/track")
async def track_expenses(
    req: TrackerRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Analyze expenses"""
    result = await proxy.proxy_to_llm("/track", "POST", req.dict())
    return result

@router.post("/llm/alert")
async def get_alert(
    req: AlertRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Generate spending alert"""
    result = await proxy.proxy_to_llm("/alert", "POST", req.dict())
    return result

@router.get("/llm/models")
async def list_models(
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """List available LLM models"""
    result = await proxy.proxy_to_llm("/models", "GET")
    return result

@router.post("/llm/switch-model")
async def switch_model(
    model: str,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Switch LLM model"""
    result = await proxy.proxy_to_llm(f"/switch-model?model={model}", "POST")
    return result


# ===========================
# DB SERVICE PROXIES (Protected)
# ===========================
class ChatRequest(BaseModel):
    role: str
    content: str


class GoalRequest(BaseModel):
    name: str
    target_amount: float
    months: int

class InvestmentRequest(BaseModel):
    name: str
    value: float

# Chat History
@router.post("/db/chat")
async def save_chat(
    req: ChatRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Save chat message"""
    data = {"user_id": user["user_id"], **req.dict()}
    result = await proxy.proxy_to_db("/chat_history/", "POST", data)
    return result

@router.get("/db/chat")
async def get_chat_history(
    limit: int = 50,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Get chat history"""
    result = await proxy.proxy_to_db(f"/chat_history/{user['user_id']}?limit={limit}", "GET")
    return result

# Expenses
class ExpenseRequest(BaseModel):
    category: str
    amount: float

class ExpenseUpdateRequest(BaseModel):
    amount: Optional[float] = None
    category: Optional[str] = None

@router.post("/db/expenses")
async def add_expense(
    req: ExpenseRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Add expense"""
    data = {"user_id": user["user_id"], **req.dict()}
    result = await proxy.proxy_to_db("/expenses/", "POST", data)
    return result

@router.get("/db/expenses")
async def get_expenses(
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Get user expenses"""
    result = await proxy.proxy_to_db(f"/expenses/{user['user_id']}", "GET")
    return result

@router.get("/db/expenses/summary")
async def get_expense_summary(
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Get expense summary"""
    result = await proxy.proxy_to_db(f"/expenses/{user['user_id']}/summary", "GET")
    return result

@router.put("/db/expenses/{expense_id}")
async def update_expense(
    expense_id: int,
    update_data: ExpenseUpdateRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Update expense"""
    data = {}
    if update_data.amount is not None:
        data['amount'] = update_data.amount
    if update_data.category is not None:
        data['category'] = update_data.category
    
    result = await proxy.proxy_to_db(f"/expenses/{expense_id}", "PUT", data)
    return result

@router.delete("/db/expenses/{expense_id}")
async def delete_expense(
    expense_id: int,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Delete expense"""
    result = await proxy.proxy_to_db(f"/expenses/{expense_id}", "DELETE")
    return result

# Goals
@router.post("/db/goals")
async def add_goal(
    req: GoalRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Add saving goal"""
    data = {"user_id": user["user_id"], **req.dict()}
    result = await proxy.proxy_to_db("/goals/", "POST", data)
    return result

@router.get("/db/goals")
async def get_goals(
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Get user goals"""
    result = await proxy.proxy_to_db(f"/goals/{user['user_id']}", "GET")
    return result

# Investments
@router.post("/db/investments")
async def add_investment(
    req: InvestmentRequest,
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Add investment"""
    data = {"user_id": user["user_id"], **req.dict()}
    result = await proxy.proxy_to_db("/investments/", "POST", data)
    return result

@router.get("/db/investments")
async def get_investments(
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Get user investments"""
    result = await proxy.proxy_to_db(f"/investments/{user['user_id']}", "GET")
    return result

# User Profile
@router.get("/db/profile")
async def get_user_profile(
    user: dict = Depends(get_current_user),
    proxy: ProxyClient = Depends(get_proxy_client)
):
    """Get user profile"""
    result = await proxy.proxy_to_db(f"/users/{user['user_id']}", "GET")
    return result