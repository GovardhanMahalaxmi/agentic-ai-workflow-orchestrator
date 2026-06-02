"""
Research Agent — web search, summarisation, and fact-checking.
Uses Tavily search API + LLM synthesis.
"""
import logging
from langchain_core.messages import AIMessage, SystemMessage, HumanMessage
from langchain.agents import create_react_agent, AgentExecutor
from langchain import hub

from backend.core.llm import get_llm
from backend.core.prompts import RESEARCH_AGENT_PROMPT
from backend.core.state import AgentState
from backend.tools.web_search import get_web_search_tool
from backend.core.config import settings

logger = logging.getLogger(__name__)


def run_research_agent(state: AgentState) -> AgentState:
    """Execute research agent with web search tools."""
    logger.info(f"Research agent started | run_id={state['run_id']}")

    llm = get_llm()
    tools = [get_web_search_tool()]

    # ReAct agent — Reason + Act loop
    try:
        prompt = hub.pull("hwchase17/react")
    except Exception:
        from langchain_core.prompts import PromptTemplate
        prompt = PromptTemplate.from_template(
            "System: {system}\n\nTools: {tools}\nTool names: {tool_names}\n\n"
            "User: {input}\n\nScratchpad: {agent_scratchpad}"
        )

    agent = create_react_agent(llm=llm, tools=tools, prompt=prompt)
    executor = AgentExecutor(
        agent=agent,
        tools=tools,
        max_iterations=settings.MAX_ITERATIONS,
        verbose=True,
        handle_parsing_errors=True,
        return_intermediate_steps=True,
    )

    query = (
        f"{RESEARCH_AGENT_PROMPT}\n\n"
        f"Research task: {state['user_input']}"
    )

    try:
        result = executor.invoke({"input": query})
        final_answer = result.get("output", "Research completed.")
        steps = result.get("intermediate_steps", [])
        sources = [
            step[1] for step in steps
            if isinstance(step[1], str) and step[1].startswith("http")
        ]
        confidence = 0.9 if len(sources) > 0 else 0.6

    except Exception as e:
        logger.error(f"Research agent error: {e}")
        final_answer = f"Research encountered an issue: {str(e)}"
        sources = []
        confidence = 0.3

    return {
        **state,
        "final_answer": final_answer,
        "sources": sources,
        "confidence": confidence,
        "messages": state["messages"] + [AIMessage(content=final_answer)],
    }
