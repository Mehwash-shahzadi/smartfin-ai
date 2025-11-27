from fastapi import FastAPI
from routes import router
from utils.db_client import engine, Base
from dotenv import load_dotenv

load_dotenv()

# Create tables (runs on startup)
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SmartFin AI and DB Service", version="1.0")
app.include_router(router)

@app.get("/")
def health():
    return {"status": "DB Service running", "database": "PostgreSQL"}