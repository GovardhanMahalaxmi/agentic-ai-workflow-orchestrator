"""Web search tool — Tavily API for real-time web research."""
from langchain_core.tools import BaseTool
from backend.core.config import settings


def get_web_search_tool() -> BaseTool:
    """Returns Tavily web search tool."""
    try:
        from langchain_community.tools.tavily_search import TavilySearchResults
        return TavilySearchResults(
            api_key=settings.TAVILY_API_KEY,
            max_results=5,
            description=(
                "Search the web for current information. "
                "Use for: recent news, facts, market data, company info."
            ),
        )
    except Exception:
        from langchain_core.tools import tool

        @tool
        def mock_search(query: str) -> str:
            """Mock web search — configure TAVILY_API_KEY for real search."""
            return f"[Mock Search] Results for: '{query}'. Set TAVILY_API_KEY for live results."

        return mock_search
