"""Agentic AI Workflow Orchestrator — FastAPI entrypoint."""
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.api.routes import router
from backend.core.config import settings

logging.basicConfig(
    level=getattr(logging, settings.LOG_LEVEL),
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info(f"Starting Agentic AI Workflow Orchestrator | env={settings.APP_ENV}")
    logger.info(f"LLM provider: {settings.LLM_PROVIDER} | HITL enabled: {settings.HITL_ENABLED}")
    yield
    logger.info("Shutting down...")


app = FastAPI(
    title="Agentic AI Workflow Orchestrator",
    description=(
        "Enterprise multi-agent framework — Research, Writing, Data, Support, and Onboarding agents "
        "orchestrated via LangGraph with OCI Generative AI. "
        "Built by Govardhan Mahalaxmi — AI Lead & Architect @ Oracle."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router, prefix="/api/v1")


@app.get("/")
async def root():
    return {
        "service": "Agentic AI Workflow Orchestrator",
        "agents": ["research", "writing", "data", "support", "onboarding"],
        "version": "1.0.0",
        "author": "Govardhan Mahalaxmi — AI Lead & Architect @ Oracle",
        "docs": "/docs",
    }
