"""
Orchestrator — LangGraph StateGraph that routes user requests
to the appropriate specialist agent and manages execution state.

Flow:
  START → classify_intent → [research|writing|data|support|onboarding]
        → check_hitl → (human_approval?) → finalise → END
"""
import logging
import uuid
from typing import Literal

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import HumanMessage, SystemMessage

from backend.core.state import AgentState
from backend.core.llm import get_llm
from backend.core.prompts import ORCHESTRATOR_PROMPT
from backend.core.config import settings
from backend.agents.research.agent import run_research_agent
from backend.agents.writing.agent import run_writing_agent
from backend.agents.data.agent import run_data_agent
from backend.agents.support.agent import run_support_agent
from backend.agents.onboarding.agent import run_onboarding_agent

logger = logging.getLogger(__name__)

AgentType = Literal["research", "writing", "data", "support", "onboarding"]


# ── Graph Nodes ────────────────────────────────────────────────────────────────

def classify_intent(state: AgentState) -> AgentState:
    """Classify user intent and select the appropriate agent."""
    llm = get_llm()
    response = llm.invoke([
        SystemMessage(content=ORCHESTRATOR_PROMPT),
        HumanMessage(content=state["user_input"]),
    ])
    agent_type = response.content.strip().lower()

    valid_agents = {"research", "writing", "data", "support", "onboarding"}
    if agent_type not in valid_agents:
        agent_type = "research"  # safe default

    logger.info(f"Intent classified: agent={agent_type} | input='{state['user_input'][:60]}'")
    return {**state, "agent_type": agent_type, "status": "running", "iterations": 0}


def route_to_agent(state: AgentState) -> AgentType:
    """LangGraph conditional edge — routes to the classified agent."""
    return state["agent_type"]


def check_hitl(state: AgentState) -> AgentState:
    """Check if human approval is needed before returning the answer."""
    if not settings.HITL_ENABLED:
        return {**state, "needs_approval": False, "approved": True}

    confidence = state.get("confidence", 1.0)
    needs_approval = confidence < settings.HITL_CONFIDENCE_THRESHOLD

    if needs_approval:
        logger.info(f"HITL triggered: confidence={confidence:.2f} < threshold={settings.HITL_CONFIDENCE_THRESHOLD}")

    return {**state, "needs_approval": needs_approval, "approved": not needs_approval}


def route_hitl(state: AgentState) -> Literal["finalise", "await_approval"]:
    return "await_approval" if state.get("needs_approval") else "finalise"


def await_approval(state: AgentState) -> AgentState:
    """Pause point — waits for human approval via API."""
    return {**state, "status": "waiting_approval"}


def finalise(state: AgentState) -> AgentState:
    """Mark workflow as complete."""
    return {**state, "status": "done"}


# ── Graph Builder ──────────────────────────────────────────────────────────────

def build_graph() -> StateGraph:
    graph = StateGraph(AgentState)

    # Nodes
    graph.add_node("classify_intent", classify_intent)
    graph.add_node("research", run_research_agent)
    graph.add_node("writing", run_writing_agent)
    graph.add_node("data", run_data_agent)
    graph.add_node("support", run_support_agent)
    graph.add_node("onboarding", run_onboarding_agent)
    graph.add_node("check_hitl", check_hitl)
    graph.add_node("await_approval", await_approval)
    graph.add_node("finalise", finalise)

    # Edges
    graph.add_edge(START, "classify_intent")
    graph.add_conditional_edges("classify_intent", route_to_agent, {
        "research": "research",
        "writing": "writing",
        "data": "data",
        "support": "support",
        "onboarding": "onboarding",
    })
    for agent in ["research", "writing", "data", "support", "onboarding"]:
        graph.add_edge(agent, "check_hitl")

    graph.add_conditional_edges("check_hitl", route_hitl, {
        "finalise": "finalise",
        "await_approval": "await_approval",
    })
    graph.add_edge("await_approval", END)
    graph.add_edge("finalise", END)

    return graph.compile(checkpointer=MemorySaver())


# Compiled graph singleton
orchestrator = build_graph()


async def run_workflow(user_input: str, session_id: str = None) -> AgentState:
    """Entry point — run a full agent workflow."""
    run_id = str(uuid.uuid4())
    session_id = session_id or run_id

    initial_state: AgentState = {
        "run_id": run_id,
        "session_id": session_id,
        "user_input": user_input,
        "agent_type": "",
        "messages": [HumanMessage(content=user_input)],
        "chat_history": [],
        "plan": [],
        "current_step": 0,
        "observations": [],
        "tool_calls": [],
        "iterations": 0,
        "final_answer": "",
        "sources": [],
        "confidence": 1.0,
        "needs_approval": False,
        "approval_reason": "",
        "approved": False,
        "error": "",
        "status": "running",
    }

    config = {"configurable": {"thread_id": session_id}}
    result = await orchestrator.ainvoke(initial_state, config=config)
    return result
