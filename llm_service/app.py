# app.py
from fastapi import FastAPI
from routes import router
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="SmartFin AI – LLM Service",
    description="Financial AI powered by HuggingFace Inference API",
    version="1.0"
)

app.include_router(router)

@app.get("/")
def health():
    return {
        "status": "running",
        "port": os.getenv("LLM_SERVICE_PORT", "8001"),
        "default_model": "llama"
    }