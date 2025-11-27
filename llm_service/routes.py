from fastapi import APIRouter
from models.schemas import AdviceRequest, AdviceResponse,PlanRequest,TrackerRequest,AlertRequest
from services.adviser import get_advice
from services.notifier import generate_alert
from services.planner import create_financial_plan
from services.tracker import analyze_expenses
from utils.hf_client import LLMClient

router = APIRouter()
llm = LLMClient()

@router.post("/advise", response_model=AdviceResponse)
async def advise(req: AdviceRequest):
    advice = await get_advice(req.user_query, req.user_profile)
    return AdviceResponse(
        advice=advice,
        model_used=llm.current()
    )

@router.get("/models")
async def list_models():
    return {"models": llm.available_models()}

@router.post("/switch-model")
async def switch(model: str):
    result = llm.switch_model(model)
    return {"status": result}


@router.post("/plan")
async def plan(req: PlanRequest):
    result = await create_financial_plan(req.goal, req.income, req.expenses, req.months)
    return {"plan": result, "model": llm.current()}

@router.post("/track")
async def track(req: TrackerRequest):
    result = await analyze_expenses(req.expenses)
    return {"analysis": result, "model": llm.current()}

@router.post("/alert")
async def alert(req: AlertRequest):
    result = await generate_alert(req.spending, req.budget, req.goal_progress)
    return {"alert": result, "model": llm.current()}