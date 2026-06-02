"""
Data Analyst Agent — SQL query generation, execution, and insight generation.
Connects to Oracle Database (primary) with PostgreSQL fallback.
"""
import logging
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from backend.core.llm import get_llm
from backend.core.prompts import DATA_AGENT_PROMPT
from backend.core.state import AgentState
from backend.tools.db_query import get_db_query_tool
from backend.core.config import settings

logger = logging.getLogger(__name__)


def run_data_agent(state: AgentState) -> AgentState:
    """Execute data analyst agent — generates SQL, runs queries, surfaces insights."""
    logger.info(f"Data agent started | run_id={state['run_id']}")

    llm = get_llm()

    # Step 1: Generate SQL from natural language
    sql_generation_prompt = f"""
{DATA_AGENT_PROMPT}

User request: {state['user_input']}

Generate a safe, read-only SQL query for Oracle Database to answer this request.
Return ONLY the SQL query, nothing else. Use standard Oracle SQL syntax.
Ensure the query uses SELECT only (no DML).
"""
    try:
        sql_response = llm.invoke([HumanMessage(content=sql_generation_prompt)])
        sql_query = sql_response.content.strip()

        # Step 2: Execute query
        db_tool = get_db_query_tool()
        query_result = db_tool.run(sql_query)

        # Step 3: Generate insight from result
        insight_prompt = f"""
{DATA_AGENT_PROMPT}

Original question: {state['user_input']}
SQL executed: {sql_query}
Query result: {query_result}

Provide a clear business insight summary of these results.
Highlight key findings, trends, or anomalies. Use plain language.
"""
        insight_response = llm.invoke([
            SystemMessage(content=DATA_AGENT_PROMPT),
            HumanMessage(content=insight_prompt),
        ])

        final_answer = (
            f"**SQL Query:**\n```sql\n{sql_query}\n```\n\n"
            f"**Results:**\n{query_result}\n\n"
            f"**Insights:**\n{insight_response.content}"
        )
        confidence = 0.85

    except Exception as e:
        logger.error(f"Data agent error: {e}")
        final_answer = f"Data agent encountered an issue: {str(e)}"
        confidence = 0.2

    return {
        **state,
        "final_answer": final_answer,
        "sources": ["Oracle Database"],
        "confidence": confidence,
        "messages": state["messages"] + [AIMessage(content=final_answer)],
    }
