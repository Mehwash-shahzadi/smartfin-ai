from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes import router
from utils.proxy_client import proxy_client
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="SmartFin AI Gateway",
    description="API Gateway with Authentication & Service Routing",
    version="1.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)

@app.on_event("shutdown")
async def shutdown_event():
    await proxy_client.close()

@app.get("/")
def health():
    return {
        "status": "Gateway running",
        "port": os.getenv("GATEWAY_PORT", "8000"),
        "services": {
            "llm": os.getenv("LLM_SERVICE_URL", "http://localhost:8001"),
            "db": os.getenv("DB_SERVICE_URL", "http://localhost:8002")
        }
    }

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "gateway"}