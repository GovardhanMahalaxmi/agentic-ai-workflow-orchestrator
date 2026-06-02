"""Onboarding Agent — personalised employee onboarding plans and checklists."""
import logging
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend.core.llm import get_llm
from backend.core.prompts import ONBOARDING_AGENT_PROMPT
from backend.core.state import AgentState

logger = logging.getLogger(__name__)


def run_onboarding_agent(state: AgentState) -> AgentState:
    """Generate personalised onboarding plan for a new employee."""
    logger.info(f"Onboarding agent started | run_id={state['run_id']}")

    llm = get_llm()

    onboarding_prompt = f"""
{ONBOARDING_AGENT_PROMPT}

Employee onboarding request: {state['user_input']}

Generate a structured onboarding plan with:

## 30-Day Plan
- Week 1: Orientation and setup tasks
- Week 2-3: Role-specific learning
- Week 4: Integration and first deliverables

## Key Checklists
- IT setup (accounts, tools, access)
- HR compliance (policies, training)
- Team introductions
- Role-specific onboarding

## Training Path
- Mandatory compliance training (with deadlines)
- Role-specific skills development
- Recommended learning resources

Format clearly with checkboxes ([ ]) for actionable items.
"""

    try:
        response = llm.invoke([
            SystemMessage(content=ONBOARDING_AGENT_PROMPT),
            HumanMessage(content=onboarding_prompt),
        ])

        final_answer = response.content
        confidence = 0.9

    except Exception as e:
        logger.error(f"Onboarding agent error: {e}")
        final_answer = f"Onboarding agent encountered an issue: {str(e)}"
        confidence = 0.0

    return {
        **state,
        "final_answer": final_answer,
        "sources": ["HR Policy Documents", "Oracle Onboarding Framework"],
        "confidence": confidence,
        "messages": state["messages"] + [AIMessage(content=final_answer)],
    }
