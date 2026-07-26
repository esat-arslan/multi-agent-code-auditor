from fastapi import FastAPI
from app.api.endpoints import review
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Multi-agent automated code review system powered by LangGraph and various LLMs",
)

app.include_router(review.router, prefix="/api/v1")

@app.get("/health", tags=["System"])
async def health_check():
    return {"status": "ok", "app": settings.PROJECT_NAME}