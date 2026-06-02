"""Support Agent — ticket triage, resolution, and escalation."""
import logging
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend.core.llm import get_llm
from backend.core.prompts import SUPPORT_AGENT_PROMPT
from backend.core.state import AgentState

logger = logging.getLogger(__name__)

TRIAGE_CATEGORIES = {
    "billing": ["invoice", "payment", "charge", "refund", "subscription"],
    "technical": ["error", "bug", "crash", "not working", "broken", "failed"],
    "access": ["login", "password", "permission", "access denied", "locked"],
    "general": [],  # catch-all
}

SEVERITY_KEYWORDS = {
    "critical": ["urgent", "critical", "down", "outage", "emergency", "asap"],
    "high": ["important", "priority", "blocking", "cannot work"],
    "medium": ["issue", "problem", "error", "broken"],
    "low": ["question", "help", "how to", "wondering"],
}


def _classify_ticket(text: str) -> tuple[str, str]:
    """Classify ticket category and severity."""
    text_lower = text.lower()

    category = "general"
    for cat, keywords in TRIAGE_CATEGORIES.items():
        if any(kw in text_lower for kw in keywords):
            category = cat
            break

    severity = "medium"
    for sev, keywords in SEVERITY_KEYWORDS.items():
        if any(kw in text_lower for kw in keywords):
            severity = sev
            break

    return category, severity


def run_support_agent(state: AgentState) -> AgentState:
    """Execute support agent — triage, resolve, or escalate."""
    logger.info(f"Support agent started | run_id={state['run_id']}")

    llm = get_llm()
    category, severity = _classify_ticket(state["user_input"])

    support_prompt = f"""
{SUPPORT_AGENT_PROMPT}

Ticket details:
- Category: {category}
- Severity: {severity}
- Customer message: {state['user_input']}

Provide:
1. Acknowledgement of the issue
2. Step-by-step resolution (if possible)
3. Escalation recommendation (if needed)
4. Expected resolution time

If you cannot resolve with confidence, clearly state that escalation is needed.
"""

    try:
        response = llm.invoke([
            SystemMessage(content=SUPPORT_AGENT_PROMPT),
            HumanMessage(content=support_prompt),
        ])

        final_answer = (
            f"**Ticket Classification:** {category.title()} | Severity: {severity.upper()}\n\n"
            f"{response.content}"
        )

        # Low confidence if critical severity — always escalate
        confidence = 0.5 if severity == "critical" else 0.85

    except Exception as e:
        logger.error(f"Support agent error: {e}")
        final_answer = f"Support agent encountered an issue: {str(e)}"
        confidence = 0.0

    return {
        **state,
        "final_answer": final_answer,
        "sources": [],
        "confidence": confidence,
        "approval_reason": "Critical ticket requires human review" if severity == "critical" else "",
        "messages": state["messages"] + [AIMessage(content=final_answer)],
    }
