# RAG-Based Pharma Compliance Platform — Implementation Plan

## Goal
Build an industry-grade, AI-powered pharmaceutical compliance platform with three modules:
1. **SOP Injection** — Auto-convert PDF SOPs into ARIS process artifacts with semantic change detection
2. **Process Mining** — Clinical trial conformance checking with risk scoring and prediction
3. **Digital Job Coach** — RAG-based smart search evolving into an agentic workflow orchestrator

## User Review Required
None right now. We are proceeding with Phase 0 setup and creating folders for data upload. Note that we will be using **OpenAI API** as requested instead of Gemini.

## Execution Order & Dependencies
- **Phase 0:** Project Scaffolding
- **Phase 1:** RAG Foundation (Module 3 - Smart Search)
- **Phase 2:** SOP Injection (Module 1)
- **Phase 3:** Process Mining (Module 2)
- **Phase 4:** Agentic Layer (Module 3 - Phases 2 & 3)
- **Phase 5:** Production Hardening

## Proposed Changes
### Phase 0 — Project Scaffolding
Sets up the monorepo structure, dev environment, and shared utilities.

- Create the `pharma-rag-platform` directory.
- Scaffold `backend`, `frontend`, `data` structure.
- Create `.env` placeholder for the OpenAI API key.
- Setup `docker-compose.yml` and `requirements.txt`.

### Phase 1 — RAG Foundation (Module 3: Smart Search)
The core RAG pipeline that all other modules depend on.
- Setup vector store with ChromaDB and OpenAI Embeddings (`text-embedding-3-small` or `text-embedding-ada-002`).
- Setup LLM Service using OpenAI.
- PDF Parser setup.

### Phase 2 — SOP Injection Pipeline (Module 1)
- Extractor using OpenAI structured outputs.
- ARIS mapping layer.
- Semantic diff engine.

### Phase 3 — Process Mining & Conformance (Module 2)
### Phase 4 — Agentic Orchestration (Module 3: Phases 2 & 3)
### Phase 5 — Production Hardening
