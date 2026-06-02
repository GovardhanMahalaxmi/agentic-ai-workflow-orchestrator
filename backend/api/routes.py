"""API routes — agent workflow execution, status, and HITL approval."""
import uuid
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional

from backend.agents.orchestrator import run_workflow

router = APIRouter()

# In-memory run store (use Redis/Oracle for production)
_runs: dict = {}


class AgentRunRequest(BaseModel):
    input: str
    session_id: Optional[str] = None


class ApprovalRequest(BaseModel):
    approved: bool
    feedback: Optional[str] = None


@router.post("/agent/run")
async def run_agent(request: AgentRunRequest):
    """Run an agent workflow. Auto-selects the best agent for the task."""
    if not request.input.strip():
        raise HTTPException(status_code=400, detail="Input cannot be empty.")

    result = await run_workflow(
        user_input=request.input,
        session_id=request.session_id,
    )

    _runs[result["run_id"]] = result

    return {
        "run_id": result["run_id"],
        "agent_used": result["agent_type"],
        "status": result["status"],
        "answer": result.get("final_answer", ""),
        "sources": result.get("sources", []),
        "confidence": result.get("confidence", 1.0),
        "needs_approval": result.get("needs_approval", False),
    }


@router.get("/agent/status/{run_id}")
async def get_run_status(run_id: str):
    """Get the current status of an agent workflow run."""
    run = _runs.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found.")
    return {
        "run_id": run_id,
        "status": run.get("status"),
        "agent_type": run.get("agent_type"),
        "needs_approval": run.get("needs_approval"),
        "answer": run.get("final_answer", ""),
    }


@router.post("/agent/approve/{run_id}")
async def approve_run(run_id: str, request: ApprovalRequest):
    """Submit human approval for a HITL checkpoint."""
    run = _runs.get(run_id)
    if not run:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found.")
    if run.get("status") != "waiting_approval":
        raise HTTPException(status_code=400, detail="Run is not awaiting approval.")

    _runs[run_id]["approved"] = request.approved
    _runs[run_id]["status"] = "done" if request.approved else "rejected"

    return {
        "run_id": run_id,
        "approved": request.approved,
        "status": _runs[run_id]["status"],
    }


@router.get("/agents")
async def list_agents():
    """List all available agents and their capabilities."""
    return {
        "agents": [
            {"id": "research", "name": "Research Agent", "description": "Web research, fact-checking, market analysis"},
            {"id": "writing", "name": "Writing Agent", "description": "Content creation, editing, translation"},
            {"id": "data", "name": "Data Analyst Agent", "description": "SQL queries, data insights, anomaly detection"},
            {"id": "support", "name": "Support Agent", "description": "Ticket triage, resolution, escalation"},
            {"id": "onboarding", "name": "Onboarding Agent", "description": "Employee onboarding, training plans"},
        ]
    }


@router.get("/health")
async def health():
    return {"status": "ok", "service": "Agentic AI Workflow Orchestrator"}
