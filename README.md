# 🤖 Agentic AI Workflow Orchestrator

> Enterprise multi-agent framework — autonomous AI agents that plan, act, observe, and collaborate to automate complex business workflows. Deployed on **Oracle Cloud Infrastructure (OCI)**.

[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](#)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.2+-1C3C3C?style=for-the-badge&logoColor=white)](#)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=for-the-badge&logo=fastapi&logoColor=white)](#)
[![OCI](https://img.shields.io/badge/Oracle_OCI-F80000?style=for-the-badge&logo=oracle&logoColor=white)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](#)

---

## 📌 Overview

The **Agentic AI Workflow Orchestrator** is an enterprise-grade multi-agent framework that replaces manual, repetitive business processes with intelligent, autonomous AI agents.

Each agent follows the **Plan → Act → Observe → Reflect** loop using LangGraph, with full support for:
- **Tool use** — web search, code execution, database queries, API calls
- **Short & long-term memory** — Redis session memory + Oracle DB persistence
- **Human-in-the-loop** — approval gates for high-stakes decisions
- **Multi-agent collaboration** — agents delegate subtasks to specialist agents

---

## 🏗️ Architecture

```
╔═══════════════════════════════════════════════════════════════════════╗
║              AGENTIC AI WORKFLOW ORCHESTRATOR                         ║
╠═══════════════════════════════════════════════════════════════════════╣
║                                                                       ║
║   USER / SYSTEM REQUEST                                               ║
║         │                                                             ║
║         ▼                                                             ║
║   ┌─────────────────────────────────────────────────────────────┐    ║
║   │              ORCHESTRATOR (LangGraph StateGraph)             │    ║
║   │  • Parses intent & selects the right agent                  │    ║
║   │  • Manages execution state across agent steps               │    ║
║   │  • Routes to human-in-loop when confidence is low           │    ║
║   └────────────────────────┬────────────────────────────────────┘    ║
║                            │                                          ║
║        ┌───────────────────┼────────────────────┐                    ║
║        ▼                   ▼                    ▼                    ║
║  ┌───────────┐      ┌───────────┐       ┌───────────────┐           ║
║  │ RESEARCH  │      │  WRITING  │       │  DATA ANALYST │           ║
║  │   AGENT   │      │   AGENT   │       │     AGENT     │           ║
║  │           │      │           │       │               │           ║
║  │ Web Search│      │ Draft/Edit│       │ SQL · Charts  │           ║
║  │ Summarise │      │ Translate │       │ Insights      │           ║
║  │ Fact-check│      │ Proofread │       │ Anomaly Det.  │           ║
║  └───────────┘      └───────────┘       └───────────────┘           ║
║        ▼                   ▼                    ▼                    ║
║  ┌───────────┐      ┌───────────┐                                    ║
║  │  SUPPORT  │      │ ONBOARDING│                                    ║
║  │   AGENT   │      │   AGENT   │                                    ║
║  │           │      │           │                                    ║
║  │ Ticket    │      │ HR Docs   │                                    ║
║  │ Triage    │      │ Training  │                                    ║
║  │ Resolution│      │ Checklist │                                    ║
║  └───────────┘      └───────────┘                                    ║
║                            │                                          ║
║   ┌────────────────────────▼────────────────────────────────────┐   ║
║   │                      TOOL LAYER                              │   ║
║   │  Web Search · Code Exec · DB Query · API Calls · File I/O   │   ║
║   └─────────────────────────────────────────────────────────────┘   ║
║                            │                                          ║
║   ┌────────────────────────▼────────────────────────────────────┐   ║
║   │              MEMORY & PERSISTENCE LAYER                      │   ║
║   │       Redis (short-term) · Oracle DB (long-term)             │   ║
║   └─────────────────────────────────────────────────────────────┘   ║
╚═══════════════════════════════════════════════════════════════════════╝
```

---

## 🤖 Agent Roster

| Agent | Role | Tools | Use Cases |
|---|---|---|---|
| 🔍 **Research Agent** | Web research, fact-checking, summarisation | Web Search, Scraper, Summariser | Market research, competitor analysis, news monitoring |
| ✍️ **Writing Agent** | Content creation, editing, translation | LLM, Grammar, Style | Reports, emails, documentation, blog posts |
| 📊 **Data Analyst Agent** | SQL queries, data insights, anomaly detection | DB Query, Chart Gen, Stats | Business KPIs, data quality checks, trend analysis |
| 🎧 **Support Agent** | Ticket triage, resolution, escalation | CRM API, Knowledge Base, RAG | Customer support, IT helpdesk, HR queries |
| 🚀 **Onboarding Agent** | Employee onboarding, training plans | HR System, Docs, Checklist | New hire setup, compliance training, access provisioning |

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Agent Framework** | LangGraph · LangChain · CrewAI |
| **LLM** | OCI Generative AI · Anthropic Claude · OpenAI GPT-4 |
| **Tools** | Tavily Web Search · Python REPL · OCI Functions |
| **Memory** | Redis (session) · Oracle DB 23ai (persistent) |
| **Backend** | FastAPI · Python 3.11 · Async/Await · SSE Streaming |
| **Cloud** | OCI (Container Instances · OKE · Functions · Streaming) |
| **Observability** | LangSmith · OpenTelemetry · Prometheus |

---

## 📁 Project Structure

```
agentic-ai-workflow-orchestrator/
│
├── backend/
│   ├── agents/
│   │   ├── research/
│   │   │   ├── __init__.py
│   │   │   └── agent.py          # Research agent (web search, summarise)
│   │   ├── writing/
│   │   │   ├── __init__.py
│   │   │   └── agent.py          # Writing agent (draft, edit, translate)
│   │   ├── data/
│   │   │   ├── __init__.py
│   │   │   └── agent.py          # Data analyst agent (SQL, insights)
│   │   ├── support/
│   │   │   ├── __init__.py
│   │   │   └── agent.py          # Support agent (triage, resolve)
│   │   ├── onboarding/
│   │   │   ├── __init__.py
│   │   │   └── agent.py          # Onboarding agent (HR, training)
│   │   └── orchestrator.py       # LangGraph orchestrator (routes to agents)
│   │
│   ├── core/
│   │   ├── config.py             # Settings & environment config
│   │   ├── llm.py                # LLM initialisation (OCI / Claude / GPT-4)
│   │   ├── state.py              # LangGraph shared state schema
│   │   └── prompts.py            # Agent system prompts
│   │
│   ├── tools/
│   │   ├── web_search.py         # Tavily web search tool
│   │   ├── code_executor.py      # Python REPL code execution
│   │   ├── db_query.py           # Oracle DB / SQL query tool
│   │   └── file_tools.py         # File read/write tools
│   │
│   ├── memory/
│   │   ├── short_term.py         # Redis session memory
│   │   └── long_term.py          # Oracle DB persistent memory
│   │
│   ├── api/
│   │   └── routes.py             # FastAPI endpoints
│   │
│   └── main.py                   # FastAPI app entrypoint
│
├── docs/
│   └── agent-design.md           # Agent design decisions
│
├── scripts/
│   └── run_example.py            # Example workflow runs
│
├── .github/workflows/ci.yml
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

---

## ⚡ Quick Start

```bash
git clone https://github.com/GovardhanMahalaxmi/Agentic-AI-Workflow-Orchestrator.git
cd Agentic-AI-Workflow-Orchestrator
cp .env.example .env
# Edit .env with your keys
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8001
```

---

## 🔑 Environment Variables

```env
# LLM
LLM_PROVIDER=oci
OCI_COMPARTMENT_ID=ocid1.xxx
OCI_GENAI_ENDPOINT=https://inference.generativeai.us-chicago-1.oci.oraclecloud.com
OCI_MODEL_ID=cohere.command-r-plus
ANTHROPIC_API_KEY=sk-ant-xxx
OPENAI_API_KEY=sk-xxx

# Tools
TAVILY_API_KEY=tvly-xxx
ENABLE_CODE_EXECUTION=true

# Oracle DB
ORACLE_DB_DSN=localhost:1521/FREEPDB1
ORACLE_DB_USER=agent_user
ORACLE_DB_PASSWORD=xxx

# Redis
REDIS_URL=redis://localhost:6379

# Human-in-the-loop
HITL_ENABLED=true
HITL_CONFIDENCE_THRESHOLD=0.7
```

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/v1/agent/run` | Run an agent workflow (streaming) |
| `GET` | `/api/v1/agent/status/{run_id}` | Get workflow run status |
| `POST` | `/api/v1/agent/approve/{run_id}` | Approve a human-in-loop checkpoint |
| `GET` | `/api/v1/agents` | List all available agents |
| `GET` | `/api/v1/health` | Health check |

---

## 🧠 Key Architecture Decisions

| Decision | Choice | Reason |
|---|---|---|
| **Graph framework** | LangGraph | Stateful graphs enable complex multi-step agent flows with branching and cycles |
| **Agent isolation** | One agent per module | Clean separation of concerns; each agent can be updated/scaled independently |
| **Human-in-loop** | Confidence-threshold gate | Agents approve autonomously above 0.7 confidence; escalate to human below |
| **Memory** | Redis + Oracle DB | Redis for sub-10ms session reads; Oracle for audit trail and long-term learning |
| **Tool execution** | Sandboxed Python REPL | Code execution isolated per session to prevent side effects |
| **LLM routing** | OCI GenAI → Claude fallback | Enterprise data residency on OCI; Claude for complex reasoning tasks |

---

## 🗺️ Roadmap

- [x] Research, Writing, Data, Support, Onboarding agents
- [x] LangGraph orchestration with state management
- [x] Human-in-the-loop approval gates
- [x] Redis + Oracle memory
- [x] OCI Generative AI integration
- [ ] Agent learning from feedback (RLHF loop)
- [ ] Visual workflow builder UI
- [ ] Agent performance analytics dashboard
- [ ] OCI Streaming for real-time agent event feed

---

## 👤 Author

**Govardhan Mahalaxmi** — AI Lead & Architect @ Oracle

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=flat&logo=linkedin)](https://linkedin.com/in/govardhan-mahalaxmi-248743136)
[![Email](https://img.shields.io/badge/Email-ml.govardhan@gmail.com-EA4335?style=flat&logo=gmail)](mailto:ml.govardhan@gmail.com)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.
