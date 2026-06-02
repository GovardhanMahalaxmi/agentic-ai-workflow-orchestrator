"""LLM factory — OCI GenAI primary, Claude/GPT-4 fallback."""
import logging
from functools import lru_cache
from langchain_core.language_models import BaseChatModel
from backend.core.config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=4)
def get_llm(streaming: bool = False) -> BaseChatModel:
    provider = settings.LLM_PROVIDER
    logger.info(f"Initialising LLM: provider={provider}, streaming={streaming}")

    if provider == "oci":
        return _oci_llm(streaming)
    elif provider == "anthropic":
        return _anthropic_llm(streaming)
    return _openai_llm(streaming)


def _oci_llm(streaming: bool) -> BaseChatModel:
    try:
        from langchain_community.chat_models.oci_generative_ai import ChatOCIGenAI
        return ChatOCIGenAI(
            model_id=settings.OCI_MODEL_ID,
            service_endpoint=settings.OCI_GENAI_ENDPOINT,
            compartment_id=settings.OCI_COMPARTMENT_ID,
            model_kwargs={"temperature": 0.1, "max_tokens": settings.MAX_TOKENS},
            streaming=streaming,
        )
    except Exception as e:
        logger.warning(f"OCI GenAI unavailable ({e}), falling back to Claude")
        return _anthropic_llm(streaming)


def _anthropic_llm(streaming: bool) -> BaseChatModel:
    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(
        model="claude-3-5-sonnet-20241022",
        api_key=settings.ANTHROPIC_API_KEY,
        max_tokens=settings.MAX_TOKENS,
        streaming=streaming,
    )


def _openai_llm(streaming: bool) -> BaseChatModel:
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(
        model="gpt-4o",
        api_key=settings.OPENAI_API_KEY,
        max_tokens=settings.MAX_TOKENS,
        streaming=streaming,
    )
