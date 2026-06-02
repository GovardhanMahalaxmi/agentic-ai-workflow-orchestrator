"""Writing Agent — content creation, editing, and translation."""
import logging
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend.core.llm import get_llm
from backend.core.prompts import WRITING_AGENT_PROMPT
from backend.core.state import AgentState

logger = logging.getLogger(__name__)


def run_writing_agent(state: AgentState) -> AgentState:
    """Execute writing agent — drafts, edits, or translates content."""
    logger.info(f"Writing agent started | run_id={state['run_id']}")

    llm = get_llm()

    messages = [
        SystemMessage(content=WRITING_AGENT_PROMPT),
        HumanMessage(content=state["user_input"]),
    ]

    try:
        response = llm.invoke(messages)
        final_answer = response.content
        confidence = 0.95  # Writing agent is high-confidence by nature

    except Exception as e:
        logger.error(f"Writing agent error: {e}")
        final_answer = f"Writing agent encountered an issue: {str(e)}"
        confidence = 0.0

    return {
        **state,
        "final_answer": final_answer,
        "sources": [],
        "confidence": confidence,
        "messages": state["messages"] + [AIMessage(content=final_answer)],
    }
