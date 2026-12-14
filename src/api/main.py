from fastapi import FastAPI

from src.api.analytics import router as analytics_router
from src.api.text_to_sql import router as text_to_sql_router

app = FastAPI(
    title="VeriQuery API",
    description="AI-Powered Business Intelligence and Analytics Platform",
    version="1.0.0"
)

app.include_router(analytics_router)
app.include_router(text_to_sql_router)


@app.get("/")
def home():
    return {
        "project": "VeriQuery",
        "message": "Welcome to VeriQuery API!",
        "status": "Running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "VeriQuery Backend"
    }

from src.api.agent import router as agent_router
app.include_router(agent_router)
