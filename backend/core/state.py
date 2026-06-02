"""
Shared state schema for LangGraph agent workflows.
State is passed between nodes and persisted across steps.
"""
from typing import Annotated, Any, TypedDict
from langgraph.graph.message import add_messages


class AgentState(TypedDict):
    """Shared state schema across all agent nodes in the graph."""

    # Core
    run_id: str
    session_id: str
    user_input: str
    agent_type: str                  # which agent was selected

    # Conversation
    messages: Annotated[list, add_messages]
    chat_history: list[dict]

    # Agent execution
    plan: list[str]                  # steps the agent plans to take
    current_step: int
    observations: list[str]          # tool outputs collected so far
    tool_calls: list[dict]           # history of tool calls made
    iterations: int                  # guard against infinite loops

    # Output
    final_answer: str
    sources: list[str]
    confidence: float                # agent's self-assessed confidence (0-1)

    # Human-in-the-loop
    needs_approval: bool
    approval_reason: str
    approved: bool

    # Metadata
    error: str
    status: str                      # running | waiting_approval | done | failed
