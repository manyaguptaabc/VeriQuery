from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.agent.agent import run_agent

router = APIRouter(prefix="/agent", tags=["Agentic AI"])


class AgentRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)


@router.post("/query")
def agent_query(request: AgentRequest):
    try:
        return run_agent(request.question)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail="Agent could not process the question."
        ) from exc
