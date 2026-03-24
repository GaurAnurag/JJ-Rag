# RAG-Based Pharma Compliance Platform — Implementation Plan

## Goal

Build an industry-grade, AI-powered pharmaceutical compliance platform with three modules:
1. **SOP Injection** — Auto-convert PDF SOPs into ARIS process artifacts with semantic change detection
2. **Process Mining** — Clinical trial conformance checking with risk scoring and prediction
3. **Digital Job Coach** — RAG-based smart search evolving into an agentic workflow orchestrator

## User Review Required

> [!IMPORTANT]
> **Build Order Decision**: We start with **Module 3 Phase 1 (RAG Smart Search)** because it establishes the vector DB, embedding pipeline, and LLM integration that Modules 1 and 2 depend on. This is the foundational layer everything else builds upon.

> [!WARNING]
> **API Keys Required**: You will need to provide API keys for:
> - **Gemini API** (for LLM + embeddings) — or OpenAI as alternative
> - The plan uses **ChromaDB** (local, free) as vector DB for development, upgradeable to Pinecone/Weaviate for production

> [!IMPORTANT]
> **ARIS Integration**: Since ARIS API access may not be available immediately, we build an **ARIS mock layer** that simulates the repository. This can be swapped for the real ARIS API later without code changes.

---

## Execution Order & Dependencies

```
Phase 0: Project Scaffolding ──────────────────────────────┐
    │                                                       │
Phase 1: RAG Foundation (Module 3 - Smart Search) ─────────┤
    │   ├── Vector DB + Embedding Pipeline                  │
    │   ├── Document Ingestion (PDF → Chunks)               │ SHARED
    │   ├── RAG Query Engine (Retrieve + Generate)          │ INFRA
    │   └── Chat API + Basic Web UI                         │
    │                                                       │
Phase 2: SOP Injection (Module 1) ─────────────────────────┤
    │   ├── Entity Extraction (Steps, Roles, Systems)       │
    │   ├── ARIS Mapping Layer (with mock)                  │
    │   └── Semantic Diff Engine                            │
    │                                                       │
Phase 3: Process Mining (Module 2) ────────────────────────┤
    │   ├── Event Log Ingestion                             │
    │   ├── Conformance Checker                             │
    │   ├── Risk Scoring Dashboard                          │
    │   └── Predictive Analytics                            │
    │                                                       │
Phase 4: Agentic Layer (Module 3 - Phases 2 & 3) ─────────┤
    │   ├── User Context / Role Awareness                   │
    │   ├── Proactive Alerts                                │
    │   └── Workflow Orchestration (LangGraph)              │
    │                                                       │
Phase 5: Production Hardening ─────────────────────────────┘
        ├── Auth (Keycloak/JWT)
        ├── Audit Logging (21 CFR Part 11)
        ├── Docker + K8s Deployment
        └── Monitoring (Prometheus + Grafana)
```

---

## Proposed Changes

### Phase 0 — Project Scaffolding

Sets up the monorepo structure, dev environment, and shared utilities.

#### [NEW] Project Root Structure

```
pharma-rag-platform/
├── backend/                    # Python FastAPI backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py             # FastAPI app entry point
│   │   ├── config.py           # Settings (API keys, DB URLs)
│   │   ├── core/               # Shared core utilities
│   │   │   ├── __init__.py
│   │   │   ├── llm_service.py  # Gemini / OpenAI wrapper
│   │   │   ├── embedding.py    # Embedding service
│   │   │   ├── vector_store.py # ChromaDB / Pinecone abstraction
│   │   │   └── pdf_parser.py   # PDF ingestion utility
│   │   ├── models/             # Pydantic models + DB schemas
│   │   │   ├── __init__.py
│   │   │   ├── sop.py          # SOP document models
│   │   │   ├── event_log.py    # Event log models
│   │   │   ├── conformance.py  # Conformance result models
│   │   │   └── chat.py         # Chat session/message models
│   │   ├── modules/
│   │   │   ├── sop_injection/  # Module 1
│   │   │   ├── process_mining/ # Module 2
│   │   │   └── job_coach/      # Module 3
│   │   ├── api/                # API route definitions
│   │   │   ├── __init__.py
│   │   │   ├── routes_sop.py
│   │   │   ├── routes_mining.py
│   │   │   └── routes_chat.py
│   │   └── db/                 # Database setup
│   │       ├── __init__.py
│   │       ├── database.py     # SQLAlchemy engine
│   │       └── migrations/     # Alembic migrations
│   ├── tests/
│   │   ├── test_rag_pipeline.py
│   │   ├── test_sop_injection.py
│   │   ├── test_conformance.py
│   │   └── test_api.py
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/                   # React dashboard + chat UI
│   ├── src/
│   │   ├── App.jsx
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx   # Risk scoring dashboard
│   │   │   ├── Chat.jsx        # Job Coach chat
│   │   │   ├── SOPManager.jsx  # SOP upload + diff viewer
│   │   │   └── Admin.jsx       # Change request management
│   │   ├── components/
│   │   └── styles/
│   ├── package.json
│   └── Dockerfile
├── data/                       # Sample SOPs and test data
│   ├── sample_sops/
│   └── sample_event_logs/
├── docker-compose.yml
└── README.md
```

#### [NEW] [requirements.txt](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/requirements.txt)
- FastAPI, uvicorn, python-dotenv
- google-generativeai (Gemini SDK)
- chromadb, sentence-transformers
- langchain, langgraph
- sqlalchemy, alembic, asyncpg
- pymupdf (PDF parsing), unstructured
- pandas, scikit-learn, xgboost
- pydantic, httpx, redis

#### [NEW] [docker-compose.yml](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/docker-compose.yml)
- PostgreSQL 16 container
- Redis container
- ChromaDB container (vector store)
- Backend (FastAPI) container
- Frontend (React) container

---

### Phase 1 — RAG Foundation (Module 3: Smart Search)

The core RAG pipeline that all other modules depend on.

#### [NEW] [backend/app/core/llm_service.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/core/llm_service.py)
- `LLMService` class wrapping Gemini 1.5 Pro
- Methods: `generate()`, `generate_structured()` (JSON output), `extract_entities()`
- Retry logic, token counting, cost tracking
- Swappable backend (Gemini / OpenAI / local)

#### [NEW] [backend/app/core/embedding.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/core/embedding.py)
- `EmbeddingService` class using `text-embedding-004` (Gemini) or `sentence-transformers` (local)
- Batch embedding support for bulk ingestion
- Caching layer (Redis) to avoid re-embedding identical text

#### [NEW] [backend/app/core/vector_store.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/core/vector_store.py)
- `VectorStore` abstraction over ChromaDB (dev) / Pinecone (prod)
- Methods: `add_documents()`, `search()`, `delete()`, `update()`
- Metadata filtering (by SOP ID, document type, department)

#### [NEW] [backend/app/core/pdf_parser.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/core/pdf_parser.py)
- PDF → text extraction using PyMuPDF
- Table detection and structured extraction
- Semantic chunking (split by section headers, paragraphs — not arbitrary token counts)
- Returns `List[DocumentChunk]` with metadata (page, section, source)

#### [NEW] [backend/app/modules/job_coach/rag_engine.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/job_coach/rag_engine.py)
- `RAGEngine` class: the core retrieve-augment-generate pipeline
- Steps: embed query → vector search → re-rank → build prompt → LLM generate → attach citations
- Configurable: top_k, similarity threshold, re-ranking model

#### [NEW] [backend/app/api/routes_chat.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/api/routes_chat.py)
- `POST /api/chat` — Send a question, get RAG-generated answer with sources
- `POST /api/documents/upload` — Upload PDF, ingest into vector store
- `GET /api/documents` — List ingested documents
- `DELETE /api/documents/{id}` — Remove document from vector store
- WebSocket endpoint for streaming responses

#### [NEW] [frontend/src/pages/Chat.jsx](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/frontend/src/pages/Chat.jsx)
- Chat interface with message bubbles, source citations panel
- PDF upload with drag-and-drop
- Document library sidebar
- Streaming response display

---

### Phase 2 — SOP Injection Pipeline (Module 1)

#### [NEW] [backend/app/modules/sop_injection/extractor.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/sop_injection/extractor.py)
- `SOPExtractor` class using Gemini for structured extraction
- Prompt engineering to extract: Process Steps, Roles, Systems, Conditions, Attributes (temperatures, timings, etc.)
- Returns `List[ExtractedArtifact]` with confidence scores

#### [NEW] [backend/app/modules/sop_injection/aris_mapper.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/sop_injection/aris_mapper.py)
- `ARISMapper` class that maps extracted artifacts to ARIS meta-model
- Mock ARIS API layer (interface + mock implementation)
- Mapping rules: action verbs → steps, titles → roles, tools → systems

#### [NEW] [backend/app/modules/sop_injection/semantic_diff.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/sop_injection/semantic_diff.py)
- `SemanticDiffEngine` comparing new extractions against existing ARIS model
- Cosine similarity comparison of embeddings
- Threshold-based flagging (configurable sensitivity)
- Outputs: `List[ChangeRequest]` with confidence scores and diff details

#### [NEW] [backend/app/modules/sop_injection/change_manager.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/sop_injection/change_manager.py)
- Auto-deploy (high confidence ≥95%) vs queue for review (low confidence)
- Change request lifecycle: draft → pending → approved → deployed
- Full audit logging to PostgreSQL

#### [NEW] [backend/app/api/routes_sop.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/api/routes_sop.py)
- `POST /api/sop/upload` — Upload SOP PDF, trigger extraction pipeline
- `GET /api/sop/changes` — List pending change requests
- `POST /api/sop/changes/{id}/approve` — Approve a change request
- `GET /api/sop/diff/{id}` — View semantic diff for a specific SOP

#### [NEW] [frontend/src/pages/SOPManager.jsx](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/frontend/src/pages/SOPManager.jsx)
- SOP upload interface
- Diff viewer showing old vs new with highlighted changes
- Change request approval workflow

---

### Phase 3 — Process Mining & Conformance (Module 2)

#### [NEW] [backend/app/modules/process_mining/event_ingestion.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/process_mining/event_ingestion.py)
- Event log ingestion from CSV/JSON (simulated hospital data)
- Normalization into standard event log format (case_id, activity, timestamp, resource)
- Storage in PostgreSQL / TimescaleDB

#### [NEW] [backend/app/modules/process_mining/conformance.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/process_mining/conformance.py)
- `ConformanceChecker` class
- Golden Path definition (loaded from ARIS or config)
- Checks: missing activities, sequence violations, timing violations, resource violations
- Returns `List[ConformanceResult]` per case (trial site)

#### [NEW] [backend/app/modules/process_mining/risk_scorer.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/process_mining/risk_scorer.py)
- Per-site risk score calculation (weighted sum of violations)
- Historical trend tracking
- Configurable weights and thresholds

#### [NEW] [backend/app/modules/process_mining/predictor.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/process_mining/predictor.py)
- XGBoost / scikit-learn model trained on historical violation data
- Predict probability of future filing misses per site
- Features: average latency, violation frequency, site size, trial complexity

#### [NEW] [backend/app/api/routes_mining.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/api/routes_mining.py)
- `POST /api/mining/events/upload` — Upload event logs
- `GET /api/mining/conformance/{site_id}` — Conformance results for a site
- `GET /api/mining/risk-scores` — All site risk scores
- `GET /api/mining/predictions` — Predicted violations

#### [NEW] [frontend/src/pages/Dashboard.jsx](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/frontend/src/pages/Dashboard.jsx)
- Risk scoring heatmap / table (all trial sites)
- Site drill-down: conformance timeline, violation details
- Prediction alerts panel
- D3.js visualizations for process flows

---

### Phase 4 — Agentic Orchestration (Module 3: Phases 2 & 3)

#### [NEW] [backend/app/modules/job_coach/context_engine.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/job_coach/context_engine.py)
- `ContextEngine` pulling user role + current task from ARIS mock
- Role-based filtering of RAG results and alerts
- SOP change detection → push notifications to relevant users

#### [NEW] [backend/app/modules/job_coach/orchestrator.py](file:///C:/Users/Abcom/.gemini/antigravity/scratch/pharma-rag-platform/backend/app/modules/job_coach/orchestrator.py)
- LangGraph-based workflow orchestrator
- Tool registry: ARIS query, SAP action (mock), email, form filler
- Workflow state machine (Redis): tracks user's current step in a process
- Event listener: detects step completion → prompts next step

---

### Phase 5 — Production Hardening

#### [NEW] Auth & Security
- JWT authentication with role-based access (Keycloak or custom)
- 21 CFR Part 11 compliance: electronic signatures, audit trail
- API rate limiting, input sanitization

#### [MODIFY] All modules — Audit Logging
- Every AI decision logged with: input, output, confidence, timestamp, user
- Immutable audit log in PostgreSQL (append-only table)

#### [NEW] Docker + Kubernetes
- Multi-stage Dockerfiles for backend and frontend
- Kubernetes manifests (Deployment, Service, Ingress, HPA)
- Health checks, readiness probes, resource limits

#### [NEW] Monitoring
- Prometheus metrics: request latency, LLM token usage, error rates
- Grafana dashboards for operational visibility
- Alerting rules (PagerDuty / Slack integration)

---

## Verification Plan

### Automated Tests

#### Phase 0: Scaffolding
```bash
# Verify project structure created correctly
cd C:\Users\Abcom\.gemini\antigravity\scratch\pharma-rag-platform
python -m pytest backend/tests/ -v --tb=short
```

#### Phase 1: RAG Pipeline
```bash
# Test PDF parsing
python -m pytest backend/tests/test_rag_pipeline.py::test_pdf_parsing -v

# Test embedding + vector store
python -m pytest backend/tests/test_rag_pipeline.py::test_embedding_and_search -v

# Test full RAG query pipeline
python -m pytest backend/tests/test_rag_pipeline.py::test_rag_query -v

# Test API endpoints
python -m pytest backend/tests/test_api.py::TestChatAPI -v
```

#### Phase 2: SOP Injection
```bash
# Test entity extraction
python -m pytest backend/tests/test_sop_injection.py::test_entity_extraction -v

# Test semantic diff
python -m pytest backend/tests/test_sop_injection.py::test_semantic_diff -v

# Test change request lifecycle
python -m pytest backend/tests/test_sop_injection.py::test_change_management -v
```

#### Phase 3: Process Mining
```bash
# Test conformance checking
python -m pytest backend/tests/test_conformance.py::test_missing_activity -v
python -m pytest backend/tests/test_conformance.py::test_sequence_violation -v
python -m pytest backend/tests/test_conformance.py::test_timing_violation -v

# Test risk scoring
python -m pytest backend/tests/test_conformance.py::test_risk_score_calculation -v
```

### Browser Tests
- **Chat UI**: Open `http://localhost:5173`, upload a sample SOP PDF, ask a question, verify answer includes citations
- **SOP Manager**: Upload a new SOP version, verify semantic diff is displayed correctly
- **Dashboard**: Upload sample event logs, verify risk scores and conformance violations appear

### Manual Verification
- Upload a real FDA SOP PDF → verify extracted entities (steps, roles, systems) make sense
- Upload a modified PDF → verify semantic diff correctly identifies changed fields
- User to review LLM response quality for domain-specific pharma queries
- User to verify the dashboard accurately reflects test event log data
