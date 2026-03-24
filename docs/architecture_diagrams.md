# RAG-Based Pharma Compliance Platform — Architecture Diagrams

---

## 1. Overall System Architecture (High-Level)

```mermaid
graph TB
    subgraph External["🌐 External Data Sources"]
        PDF["📄 SOP PDFs<br/>FDA Regulations"]
        HIS["🏥 Hospital Info Systems<br/>(Epic, Cerner)"]
        CTMS["💊 Trial Management<br/>(Medidata, Veeva)"]
        ERP["💼 ERP Systems<br/>(SAP, Oracle)"]
        ARIS_EXT["🔷 ARIS Repository"]
    end

    subgraph Gateway["🚪 API Gateway Layer"]
        APIGW["API Gateway<br/>(Kong / AWS API GW)"]
        AUTH["Auth Service<br/>(Keycloak / Auth0)"]
        RATE["Rate Limiter<br/>& Request Router"]
    end

    subgraph Core["🧠 AI Core Services"]
        LLM["Gemini 1.5 Pro<br/>(Reasoning Engine)"]
        EMBED["Embedding Service<br/>(text-embedding-004)"]
        AGENT["Agentic Orchestrator<br/>(LangGraph)"]
    end

    subgraph Modules["⚙️ Business Logic Modules"]
        M1["Module 1<br/>SOP Injection Engine"]
        M2["Module 2<br/>Process Mining Engine"]
        M3["Module 3<br/>Digital Job Coach"]
    end

    subgraph Data["💾 Data Layer"]
        VDB["Vector DB<br/>(Pinecone / Weaviate)"]
        PG["PostgreSQL<br/>(Audit Trails)"]
        REDIS["Redis<br/>(Cache / Sessions)"]
        KAFKA["Apache Kafka<br/>(Event Stream)"]
        S3["Object Storage<br/>(S3 / Azure Blob)"]
    end

    subgraph UI["🖥️ Presentation Layer"]
        DASH["Risk Dashboard<br/>(React + D3.js)"]
        CHAT["Job Coach Chat<br/>(React)"]
        ADMIN["Admin Panel<br/>(Change Requests)"]
    end

    PDF --> APIGW
    HIS --> KAFKA
    CTMS --> KAFKA
    ERP --> KAFKA
    ARIS_EXT <--> APIGW

    APIGW --> AUTH
    AUTH --> RATE
    RATE --> M1
    RATE --> M2
    RATE --> M3

    M1 --> LLM
    M1 --> EMBED
    M2 --> LLM
    M3 --> AGENT
    AGENT --> LLM
    AGENT --> VDB

    EMBED --> VDB
    M1 --> PG
    M2 --> PG
    M3 --> REDIS
    KAFKA --> M2
    M1 --> S3

    M1 --> ADMIN
    M2 --> DASH
    M3 --> CHAT
```

---

## 2. Module 1 — SOP Injection Pipeline (Detailed)

```mermaid
graph LR
    subgraph Ingestion["📥 Ingestion"]
        UPLOAD["PDF Upload<br/>(Manual / Auto-Trigger)"]
        STORE["Store in S3<br/>(Version Tracked)"]
        PARSE["PDF Parser<br/>(PyMuPDF / Unstructured)"]
    end

    subgraph Extraction["🔍 AI Extraction"]
        CHUNK["Chunking Engine<br/>(Semantic Chunking)"]
        LLM_EXT["Gemini 1.5 Pro<br/>(Extract Entities)"]
        TABLE["Table Extractor<br/>(Tabular Data)"]
    end

    subgraph Mapping["🗺️ Artifact Mapping"]
        NER["Entity Classification"]
        STEP["Action Verb → Process Step"]
        ROLE["Dept / Title → Role"]
        SYS["Software / Tool → System"]
    end

    subgraph Diff["🔄 Semantic Diff"]
        EMBED_OLD["Embed Existing<br/>ARIS Model"]
        EMBED_NEW["Embed New<br/>Extracted Data"]
        COMPARE["Cosine Similarity<br/>Comparison"]
        THRESH["Threshold Gate<br/>(Significance Filter)"]
    end

    subgraph Deploy["🚀 Deployment"]
        HIGH["High Confidence<br/>(≥95%)"]
        LOW["Low Confidence<br/>(<95%)"]
        AUTO["Auto-Deploy<br/>to ARIS"]
        REVIEW["Queue for<br/>Human Review"]
        AUDIT["Audit Log<br/>(PostgreSQL)"]
    end

    UPLOAD --> STORE --> PARSE
    PARSE --> CHUNK --> LLM_EXT
    PARSE --> TABLE --> LLM_EXT
    LLM_EXT --> NER
    NER --> STEP
    NER --> ROLE
    NER --> SYS

    STEP --> EMBED_NEW
    ROLE --> EMBED_NEW
    SYS --> EMBED_NEW
    EMBED_OLD --> COMPARE
    EMBED_NEW --> COMPARE
    COMPARE --> THRESH

    THRESH --> HIGH --> AUTO --> AUDIT
    THRESH --> LOW --> REVIEW --> AUDIT
```

---

## 3. Module 2 — Process Mining & Conformance Checking (Detailed)

```mermaid
graph TB
    subgraph Sources["📊 Event Log Sources"]
        HIS2["🏥 Hospital Info System"]
        CTMS2["💊 Trial Mgmt Software"]
        LAB["🔬 Lab Systems (LIMS)"]
        EDC["📋 EDC Systems"]
    end

    subgraph Stream["🔄 Event Streaming"]
        KAFKA2["Apache Kafka"]
        TRANSFORM["ETL / Transform<br/>(Apache Spark)"]
        EVENT_STORE["Event Store<br/>(MongoDB / TimescaleDB)"]
    end

    subgraph Mining["⚙️ Process Mining Engine"]
        DISCOVER["Process Discovery<br/>(Inductive Miner)"]
        GOLDEN["Golden Path<br/>(FDA Protocol Model)"]
        CONFORM["Conformance Checker"]
    end

    subgraph Checks["🔍 Conformance Checks"]
        MISSING["Missing Activities<br/>(Skipped Steps)"]
        SEQUENCE["Sequence Violations<br/>(Wrong Order)"]
        TIMING["Timing Violations<br/>(Late Filings)"]
        RESOURCE["Resource Violations<br/>(Wrong Person)"]
    end

    subgraph Analytics["📈 Analytics & Prediction"]
        RISK["Risk Scoring<br/>(Per Site)"]
        PREDICT2["Predictive Model<br/>(XGBoost)"]
        TREND["Trend Analysis<br/>(Historical Patterns)"]
    end

    subgraph Output["🖥️ Output"]
        DASH2["Risk Dashboard"]
        ALERT["Alert System<br/>(Email / Slack / Teams)"]
        REPORT["Compliance Reports<br/>(PDF Export)"]
    end

    HIS2 --> KAFKA2
    CTMS2 --> KAFKA2
    LAB --> KAFKA2
    EDC --> KAFKA2

    KAFKA2 --> TRANSFORM --> EVENT_STORE
    EVENT_STORE --> DISCOVER
    GOLDEN --> CONFORM
    DISCOVER --> CONFORM

    CONFORM --> MISSING
    CONFORM --> SEQUENCE
    CONFORM --> TIMING
    CONFORM --> RESOURCE

    MISSING --> RISK
    SEQUENCE --> RISK
    TIMING --> RISK
    RESOURCE --> RISK

    RISK --> PREDICT2
    RISK --> TREND
    RISK --> DASH2
    PREDICT2 --> ALERT
    TREND --> REPORT
```

---

## 4. Module 3 — Digital Job Coach (RAG + Agentic) (Detailed)

```mermaid
graph TB
    subgraph User["👤 User Interaction"]
        QUERY["Employee Query<br/>'How do I ship Drug X?'"]
        NOTIFY["Push Notification<br/>'SOP Updated!'"]
        PROMPT["Step Prompt<br/>'Complete Step B now'"]
    end

    subgraph Phase1["🔍 Phase 1: Smart Search (RAG)"]
        EMBED_Q["Embed Query<br/>(text-embedding-004)"]
        SEARCH["Vector Similarity Search<br/>(Top-K Retrieval)"]
        VDB2["Vector DB<br/>(Chunked SOPs + ARIS Data)"]
        RERANK["Re-Ranker<br/>(Cross-Encoder)"]
        GEN["LLM Generate<br/>(Gemini 1.5 Pro)"]
        CITE["Citation Builder<br/>(Source Links)"]
    end

    subgraph Phase2["🎯 Phase 2: Contextual Awareness"]
        ROLE_CTX["User Role<br/>(from ARIS)"]
        TASK_CTX["Current Task<br/>(from Workflow Engine)"]
        FILTER["Context Filter<br/>(Role-Based)"]
        CHANGE_DET["Change Detector<br/>(SOP Updates)"]
    end

    subgraph Phase3["🤖 Phase 3: Agentic Orchestrator"]
        ORCHESTRATOR["LangGraph<br/>Orchestrator"]
        TOOLS["Tool Registry"]
        TOOL_ARIS["ARIS Query Tool"]
        TOOL_SAP["SAP Action Tool"]
        TOOL_EMAIL["Email Tool"]
        TOOL_FORM["Form Filler Tool"]
        STATE["Workflow State<br/>(Redis)"]
        EVENT_LISTEN["Event Listener<br/>(Step Completion)"]
    end

    QUERY --> EMBED_Q --> SEARCH
    VDB2 --> SEARCH
    SEARCH --> RERANK --> GEN --> CITE

    ROLE_CTX --> FILTER
    TASK_CTX --> FILTER
    FILTER --> GEN
    CHANGE_DET --> NOTIFY

    CITE --> ORCHESTRATOR
    EVENT_LISTEN --> ORCHESTRATOR
    ORCHESTRATOR --> TOOLS
    TOOLS --> TOOL_ARIS
    TOOLS --> TOOL_SAP
    TOOLS --> TOOL_EMAIL
    TOOLS --> TOOL_FORM
    ORCHESTRATOR --> STATE
    ORCHESTRATOR --> PROMPT
```

---

## 5. Data Flow — End-to-End Pipeline

```mermaid
sequenceDiagram
    participant REG as 📄 Regulatory Body
    participant SOP as ⚙️ SOP Injection Engine
    participant ARIS as 🔷 ARIS Repository
    participant VDB as 🗄️ Vector DB
    participant PM as 📊 Process Mining
    participant HOSP as 🏥 Hospital Site
    participant COACH as 🤖 Digital Job Coach
    participant EMP as 👤 Employee

    Note over REG,EMP: Module 1: SOP Injection Flow
    REG->>SOP: New regulation PDF published
    SOP->>SOP: Parse + Extract entities (LLM)
    SOP->>SOP: Semantic Diff vs existing model
    SOP->>ARIS: Push new artifacts (Steps, Roles, Systems)
    SOP->>VDB: Update embeddings for RAG

    Note over REG,EMP: Module 2: Process Mining Flow
    HOSP->>PM: Stream event logs (Kafka)
    PM->>PM: Conformance check vs Golden Path
    PM->>PM: Calculate risk scores
    PM-->>HOSP: ⚠️ Alert: Missing SAE report at Site 42

    Note over REG,EMP: Module 3: Digital Job Coach Flow
    EMP->>COACH: "How do I ship Drug X?"
    COACH->>VDB: Retrieve relevant SOP chunks
    COACH->>COACH: Generate answer with citations (LLM)
    COACH->>EMP: Answer + source references
    ARIS->>COACH: SOP-117 updated (trigger)
    COACH->>EMP: 🔔 "Your shipping procedure changed"
    EMP->>COACH: Completes Step A in SAP
    COACH->>EMP: "Now proceed to Step B: Generate shipping label"
```

---

## 6. Deployment Architecture (Cloud)

```mermaid
graph TB
    subgraph Cloud["☁️ Cloud Infrastructure (AWS / Azure / GCP)"]
        subgraph K8s["Kubernetes Cluster"]
            subgraph NS1["Namespace: ai-core"]
                LLM_SVC["LLM Service<br/>(3 replicas)"]
                EMBED_SVC["Embedding Service<br/>(2 replicas)"]
                AGENT_SVC["Agent Service<br/>(2 replicas)"]
            end
            subgraph NS2["Namespace: business-logic"]
                SOP_SVC["SOP Injection<br/>(2 replicas)"]
                PM_SVC["Process Mining<br/>(2 replicas)"]
                COACH_SVC["Job Coach<br/>(3 replicas)"]
            end
            subgraph NS3["Namespace: api"]
                API_SVC["FastAPI Gateway<br/>(3 replicas, Auto-scale)"]
                AUTH_SVC["Auth Service<br/>(2 replicas)"]
            end
        end

        subgraph Managed["Managed Services"]
            RDS["RDS PostgreSQL<br/>(Multi-AZ)"]
            ELASTICACHE["ElastiCache Redis<br/>(Cluster Mode)"]
            MSK["Amazon MSK<br/>(Managed Kafka)"]
            S3_2["S3 Bucket<br/>(PDF Storage)"]
            PINECONE["Pinecone<br/>(Managed Vector DB)"]
        end

        subgraph Security["🔒 Security"]
            WAF["WAF<br/>(Web App Firewall)"]
            KMS["KMS<br/>(Key Management)"]
            SECRETS["Secrets Manager"]
            VPC["VPC + Private Subnets"]
        end

        subgraph Observability["📡 Observability"]
            PROM["Prometheus<br/>+ Grafana"]
            LOGS["CloudWatch /<br/>ELK Stack"]
            TRACE["OpenTelemetry<br/>Distributed Tracing"]
        end
    end

    subgraph CDN["🌍 Edge"]
        CF["CloudFront / CDN"]
        REACT["React SPA<br/>(Dashboard + Chat)"]
    end

    CF --> WAF --> API_SVC
    API_SVC --> AUTH_SVC
    API_SVC --> SOP_SVC
    API_SVC --> PM_SVC
    API_SVC --> COACH_SVC

    SOP_SVC --> LLM_SVC
    SOP_SVC --> EMBED_SVC
    COACH_SVC --> AGENT_SVC
    AGENT_SVC --> LLM_SVC

    SOP_SVC --> RDS
    PM_SVC --> RDS
    COACH_SVC --> ELASTICACHE
    PM_SVC --> MSK
    SOP_SVC --> S3_2
    AGENT_SVC --> PINECONE

    LLM_SVC --> SECRETS
    RDS --> KMS
```

---

## 7. Database Schema (Simplified ERD)

```mermaid
erDiagram
    SOP_DOCUMENT ||--o{ SOP_VERSION : has
    SOP_VERSION ||--o{ EXTRACTED_ARTIFACT : produces
    EXTRACTED_ARTIFACT ||--o{ ARIS_MAPPING : maps_to
    ARIS_MAPPING ||--o{ CHANGE_REQUEST : triggers

    SOP_DOCUMENT {
        uuid id PK
        string title
        string source_url
        timestamp first_ingested
        string status
    }

    SOP_VERSION {
        uuid id PK
        uuid document_id FK
        int version_number
        string s3_path
        string hash_sha256
        timestamp uploaded_at
    }

    EXTRACTED_ARTIFACT {
        uuid id PK
        uuid version_id FK
        string type "step|role|system"
        string name
        text raw_text
        jsonb attributes
        float confidence_score
    }

    ARIS_MAPPING {
        uuid id PK
        uuid artifact_id FK
        string aris_object_id
        string aris_object_type
        float similarity_score
        string diff_status "new|modified|unchanged"
    }

    CHANGE_REQUEST {
        uuid id PK
        uuid mapping_id FK
        string status "draft|pending|approved|deployed"
        float confidence
        uuid approved_by FK
        timestamp created_at
        timestamp deployed_at
    }

    TRIAL_SITE ||--o{ EVENT_LOG : generates
    EVENT_LOG ||--o{ CONFORMANCE_RESULT : checked_by
    TRIAL_SITE ||--o{ RISK_SCORE : scored

    TRIAL_SITE {
        uuid id PK
        string name
        string location
        string his_system
        int active_trials
    }

    EVENT_LOG {
        uuid id PK
        uuid site_id FK
        string activity
        string resource
        timestamp event_time
        jsonb metadata
    }

    CONFORMANCE_RESULT {
        uuid id PK
        uuid event_id FK
        string check_type "missing|sequence|timing"
        string severity "low|medium|high|critical"
        text description
    }

    RISK_SCORE {
        uuid id PK
        uuid site_id FK
        float score
        float predicted_miss_probability
        timestamp calculated_at
    }

    USER_PROFILE ||--o{ CHAT_SESSION : starts
    CHAT_SESSION ||--o{ CHAT_MESSAGE : contains

    USER_PROFILE {
        uuid id PK
        string name
        string role
        string department
        string aris_role_id
    }

    CHAT_SESSION {
        uuid id PK
        uuid user_id FK
        timestamp started_at
        string context_task
    }

    CHAT_MESSAGE {
        uuid id PK
        uuid session_id FK
        string role "user|assistant"
        text content
        jsonb sources_cited
        timestamp sent_at
    }
```

---

> [!TIP]
> You can paste any of these Mermaid code blocks into [Mermaid Live Editor](https://mermaid.live) to render and export them as PNG/SVG.
