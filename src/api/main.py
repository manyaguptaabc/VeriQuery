

from fastapi import FastAPI

from src.api.analytics import router as analytics_router

app = FastAPI(
    title="VeriQuery API",
    description="AI-Powered Business Intelligence and Analytics Platform",
    version="1.0.0"
)

# Register analytics routes
app.include_router(analytics_router)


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
