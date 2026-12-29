# Vericore — System Architecture

> Codebase Security, Backed by Evidence.

| Property | Value |
|---|---|
| Project | Vericore |
| Type | Open-source, local-first codebase security and intelligence platform |
| Architecture | Modular Monolith |
| Document Version | 1.0 |
| Status | Architecture Approved |
| MVP Target | January 8, 2027 |
| Implementation Status | Not Started |

---

## 1. Product Overview

Vericore is an open-source, local-first codebase security and intelligence platform.

It combines deterministic security scanners, AST-aware code intelligence, repository graph analysis, Retrieval-Augmented Generation (RAG), and evidence-grounded LLM assistance.

The platform aims to help developers:

- Identify security vulnerabilities and exposed secrets.
- Understand code structure and relationships.
- Explore repository dependencies and call relationships.
- Ask questions about their codebase using evidence-backed retrieval.
- Understand the context and potential impact of security findings.
- Generate AI-assisted remediation proposals.
- Analyse the potential impact of code changes.

Vericore is not intended to replace established security tools such as Semgrep, Gitleaks, OSV-Scanner, or Trivy. It integrates and contextualises their findings.

### Core principles

1. Local-first execution.
2. Privacy by default.
3. Deterministic security analysis.
4. Evidence-grounded AI responses.
5. Incremental repository processing.
6. Explicit developer approval for cloud synchronisation.
7. Modular and maintainable architecture.
8. Resource-aware execution.
9. No unsupported security or runtime claims.

---

## 2. Architecture Style

Vericore will use a **Modular Monolith** architecture.

The application will have clearly separated modules within a single backend codebase.

The API and background worker will run in separate Docker containers, but they will share the same application modules and database.

Microservices are not required for the initial MVP.



## 3. Technology Stack

### Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- Typer
- Rich

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS

### Database and Persistence

- PostgreSQL
- pgvector
- PostgreSQL Full-Text Search

PostgreSQL will store application data, repository metadata, scan results, graph records, and vector embeddings.

### Background Processing

- Separate Python worker container.
- PostgreSQL-backed persistent job queue.
- `FOR UPDATE SKIP LOCKED` for concurrent job claiming.
- Job leases, heartbeats, retries, and idempotency.

Redis is not required initially.

### AI and Retrieval

- Ollama for local LLM inference.
- Qwen and other suitable open models for evaluation.
- BGE / EmbeddingGemma or benchmarked alternatives for embeddings.
- Hybrid retrieval using vector and keyword search.
- Optional reranking when evaluation demonstrates meaningful improvement.
- LlamaIndex will be evaluated against a custom retrieval pipeline.

### Code Intelligence

- Python AST.
- Tree-sitter.
- NetworkX for initial graph processing.
- PostgreSQL for persistent graph records.

### Security Tools

- Semgrep
- Gitleaks
- OSV-Scanner
- Trivy
- Bearer, only if justified by supported use cases.

---

## 4. High-Level Local Architecture

```mermaid
flowchart TD
    DEV[Developer]
    CLI[Vericore CLI]
    UI[React Dashboard]
    API[FastAPI Backend]

    DISC[Repository Discovery]
    GATE[Classification and Secret Safety Gate]

    SEC[Security Pipeline]
    CODE[Code Intelligence Pipeline]

    SCAN[Security Scanners]
    AST[AST and Tree-sitter]
    GRAPH[Repository Graph]
    RAG[RAG Pipeline]

    DB[(PostgreSQL + pgvector)]
    WORKER[Background Worker]
    LLM[Local Ollama Runtime]

    DEV --> CLI
    DEV --> UI
    CLI --> API
    UI --> API

    API --> WORKER
    WORKER --> DISC
    DISC --> GATE

    GATE --> SEC
    GATE --> CODE

    SEC --> SCAN
    CODE --> AST
    AST --> GRAPH
    AST --> RAG

    SCAN --> DB
    GRAPH --> DB
    RAG --> DB

    DB --> LLM
    LLM --> API
    API --> UI
```

The security and code intelligence pipelines share repository discovery and safety classification but remain independent after that stage.

---

## 5. Core Application Modules

### 5.1 Repository Ingestion

Responsibilities:

- Repository discovery.
- Directory traversal.
- `.gitignore` handling.
- Configurable exclusions.
- File metadata collection.
- Language classification.
- File content hashing.
- Changed, deleted, and unchanged file detection.
- Rename detection where feasible.

Repository ingestion must produce a stable inventory consumed by downstream pipelines.

#### Stable identifiers

The system will maintain:

- Repository-scoped file IDs.
- Content hashes.
- Chunk IDs.
- Index versions.
- Separate scan IDs and finding IDs.

Finding identity must not be confused with scan execution identity.

### 5.2 Security Intelligence

Responsibilities:

- Run integrated security scanners.
- Normalise scanner outputs.
- Deduplicate compatible findings.
- Preserve source evidence.
- Track severity and confidence.
- Associate findings with repository files and locations.
- Provide contextual security explanations.

Scanner findings must preserve their original source and relevant evidence.

Vericore must not claim that a potential vulnerability is a confirmed exploit unless the evidence supports that conclusion.

### 5.3 Code Intelligence

Responsibilities:

- Parse supported programming languages.
- Extract functions, classes, imports, and relevant symbols.
- Identify static relationships.
- Build repository-level structural information.
- Support code navigation and contextual retrieval.

Python AST will be used for Python-specific analysis.

Tree-sitter will support multi-language syntax analysis.

Static relationships must be labelled as inferred relationships, not verified runtime behaviour.

### 5.4 Repository Graph

NetworkX will be used as the initial graph processing engine.

Graph records and relationships will be persisted in PostgreSQL.

Potential graph entities:

- Repository
- File
- Module
- Class
- Function
- Import
- Security Finding
- Code Chunk

Potential relationships:

- CONTAINS
- IMPORTS
- DEFINES
- CALLS
- REFERENCES
- RELATED_TO

A statically inferred CALLS relationship must not be presented as confirmed runtime execution.

### 5.5 RAG and Retrieval

Responsibilities:

- Code chunking.
- Embedding generation.
- Vector storage.
- Keyword retrieval.
- Hybrid retrieval.
- Optional reranking.
- Graph-assisted retrieval.
- Evidence collection.

The retrieval pipeline must support incremental indexing.

Deleted and changed files must not leave stale chunks in the active index.

Confirmed secret-bearing content must be excluded from RAG by default.

### 5.6 LLM Orchestration

Responsibilities:

- Query understanding.
- Retrieval orchestration.
- Tool selection.
- Context construction.
- Evidence-grounded answer generation.
- Response validation.

The LLM must not independently invent repository facts.

It must use retrieved evidence and clearly communicate uncertainty.

If sufficient evidence cannot be found, it must explicitly state that the answer cannot be established from available repository evidence.

### 5.7 AI-Assisted Remediation

AI-generated code changes are proposals only.

Required workflow:

1. Identify the relevant finding.
2. Retrieve supporting source evidence.
3. Generate a proposed patch.
4. Display the diff.
5. Obtain explicit developer approval.
6. Apply the approved change.
7. Run relevant tests.
8. Run security rescanning.

No automatic source modification without developer approval.

### 5.8 Impact Analysis

Impact analysis will use static code relationships, graph traversal, and repository context.

It will identify potentially affected files and components.

Inferred impact must be clearly distinguished from verified runtime impact.

---

## 6. Repository Processing Pipeline

The common ingestion process is:

```mermaid
flowchart TD
    A[Repository Selected]
    B[Repository Discovery]
    C[File Inventory]
    D[Classification and Safety Gate]
    E[Security Pipeline]
    F[Code Intelligence Pipeline]
    G[Persist Results]
    H[Expose Results to Developer]

    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    G --> H
```

The security pipeline and RAG pipeline must not be treated as identical processes.

They share discovery and classification, then follow separate responsibilities and safety rules.

---

## 7. Scan and Job Lifecycle

Background jobs must be persistent and recoverable.

### Scan states

- PENDING
- RUNNING
- COMPLETED
- PARTIAL
- FAILED
- CANCELLED

### Job processing

The worker will use PostgreSQL-backed job claiming.

`FOR UPDATE SKIP LOCKED` will prevent multiple workers from claiming the same available job.

The system will implement:

- Job leases.
- Heartbeats.
- Retry policies.
- Idempotent processing.
- Failure tracking.
- Recovery from interrupted execution.

### Scan completion rules

A scan is COMPLETED only when all required operations have succeeded.

If a required scanner fails or times out, the scan must not be falsely reported as complete.

A scan may be PARTIAL when some results are available but required operations did not finish successfully.

A failed new scan must not corrupt previously successful results.

### Scanner execution

Scanners may execute with controlled concurrency.

Preliminary findings may be displayed as individual scanners finish.

The final consolidated report must wait until all required scanners have finished or reached a terminal failure state.

---

## 8. Incremental Processing and Data Consistency

Vericore must avoid unnecessary full repository reprocessing.

The ingestion system will use:

- Stable repository-scoped file IDs.
- Content hashes.
- Chunk IDs.
- Index versions.
- Changed-file detection.
- Deleted-file detection.
- Rename detection as a separate operation.

### Required behaviour

**Unchanged file:**
Reuse valid existing analysis where possible.

**Changed file:**
Reprocess the affected content and replace stale derived data.

**Deleted file:**
Remove its active chunks, graph relationships, and derived index records.

**Renamed file:**
Detect the rename where possible and update path-dependent references.

Updates must be transactional wherever appropriate.

Interrupted indexing must not leave the active index in an inconsistent state.

Processing must be idempotent.

---

## 9. Security and Secret Handling

Security and RAG share a common repository safety gate.

However, their handling of sensitive content differs.

### Security pipeline

Security scanners must still be able to analyse files containing secrets.

Findings must be retained, but secret values must be redacted from displayed evidence and logs.

Developers must not be able to hide security findings simply by excluding a secret-bearing file from security analysis by default.

### RAG pipeline

Confirmed secret-bearing content must be excluded from RAG by default.

The system must avoid placing raw secrets into:

- Embeddings.
- LLM prompts.
- Retrieval results.
- Logs.
- Cloud synchronisation payloads.

Safe redaction may be introduced only when technically reliable.

### LLM security

Repository content is untrusted input.

The system must defend against prompt injection and malicious repository instructions.

Tool execution must use:

- Strict schemas.
- Allowlisted operations.
- Repository-root restrictions.
- Timeouts.
- Controlled permissions.

The LLM must not receive unrestricted shell access or arbitrary local command execution.

---

## 10. Database and Persistence

PostgreSQL is the primary persistence layer.

pgvector provides vector storage and similarity search.

PostgreSQL Full-Text Search supports keyword retrieval.

### Major data categories

- Users and authentication.
- Repositories.
- Repository files and metadata.
- Scan executions.
- Security findings.
- Background jobs.
- Code symbols.
- Graph nodes and relationships.
- Code chunks.
- Embeddings.
- Index versions.
- AI interaction metadata.
- Cloud synchronisation records.

### Consistency requirements

- Finding ID and scan ID remain separate.
- Repository data must be scoped correctly.
- Index updates must handle changed and deleted files.
- Previous successful scan results must remain available when a new scan fails.
- Background jobs must support retries and idempotency.

Database schema changes will be managed through Alembic migrations.

---

## 11. Resource Management

Initial development hardware:

- AMD Ryzen 9 5900HX.
- Approximately 16 GB system RAM.
- Integrated AMD graphics.
- Limited available disk space.

The platform must avoid unrestricted simultaneous execution of expensive tasks.

Resource management includes:

- Bounded scanner concurrency.
- Controlled AST parsing.
- Batched embedding generation.
- On-demand LLM inference.
- Optional reranking based on benchmark results.
- Resource-aware background scheduling.

Tasks should not be unnecessarily serialised.

Accuracy must not be silently sacrificed to improve performance.

If a task cannot finish within available resources, its state must accurately reflect partial or failed execution.

---

## 12. API and Frontend Communication

FastAPI provides the backend API.

React and TypeScript provide the dashboard.

### Communication

- REST APIs for normal application operations.
- Server-Sent Events (SSE) for live progress.
- Polling as a fallback.

PostgreSQL remains the source of truth for job and scan state.

SSE is a progress delivery mechanism, not the persistence layer.

If an SSE connection drops, the frontend must be able to recover the latest state through API polling.

### Dashboard responsibilities

- Repository overview.
- Scan initiation.
- Scan progress.
- Security findings.
- Finding details and evidence.
- Repository code intelligence.
- RAG-based questions.
- Impact analysis.
- Remediation proposals.
- Job and scan history.

---

## 13. Local and Cloud Architecture

Vericore is local-first.

### Local capabilities

The following must work without a mandatory user account:

- Repository analysis.
- Security scanning.
- Code intelligence.
- Local RAG indexing.
- Local AI inference when a supported runtime is available.

### Hosted capabilities

Hosted services require authentication.

Local repository source code must never be uploaded by default.

Cloud synchronisation requires fresh, explicit developer approval for every sync operation.

### Synchronisation rules

- Local analysis continues offline.
- Cloud synchronisation pauses when offline.
- Local agent initiates outbound synchronisation.
- Cloud cannot access the local repository directly.
- Cloud cannot execute arbitrary commands on the local machine.
- Revoking approval stops active and pending transfers.
- Local results remain available after sync revocation.
- Previously synchronised data can be deleted upon developer request.

Only approved data may be synchronised.

---

## 14. Deployment Architecture

### Local deployment

- CLI.
- FastAPI backend.
- Background worker.
- PostgreSQL with pgvector.
- Optional Ollama runtime.
- React dashboard.

Docker Compose will coordinate local services.

### Hosted deployment

Hosted deployment will provide authenticated application services.

The cloud deployment must not require unrestricted access to private local repositories.

Cloud data handling must follow explicit synchronisation permissions.

---

## 15. Testing and Evaluation

Testing must cover functionality, correctness, security, and reliability.

### Backend tests

- API validation.
- Authentication and authorisation.
- Database operations.
- Job lifecycle.
- Retry behaviour.
- Idempotency.
- Scan state transitions.

### Security tests

- Secret detection.
- Evidence redaction.
- Prompt injection resistance.
- Tool permission enforcement.
- Repository path restrictions.
- Malicious repository content.
- Cloud sync consent and revocation.

### Code intelligence tests

- AST extraction.
- Tree-sitter parsing.
- Graph relationship correctness.
- Unsupported syntax handling.
- Incremental update consistency.

### RAG evaluation

- Retrieval relevance.
- Recall.
- Precision.
- Evidence coverage.
- Answer faithfulness.
- Hallucination resistance.
- Hybrid retrieval performance.
- Reranking improvement, if enabled.

### Integration tests

- Full repository ingestion.
- Scanner execution.
- Interrupted scans.
- Incremental indexing.
- Deleted file handling.
- Worker recovery.
- Offline behaviour.

---

## 16. MVP Scope and Future Work

### MVP priorities

The January 8, 2027 MVP must prioritise a reliable core product.

Core priorities:

1. Repository ingestion.
2. Security scanner integration.
3. Persistent scan lifecycle.
4. Finding normalisation and evidence.
5. AST-aware code intelligence foundation.
6. PostgreSQL persistence.
7. Basic repository graph.
8. RAG foundation with evidence-grounded responses.
9. Dashboard integration.
10. Testing and local deployment.

### Advanced capabilities

The following may be expanded after the core MVP:

- More language support.
- Advanced graph-assisted retrieval.
- Benchmark-driven reranking.
- Advanced impact analysis.
- AI-assisted remediation.
- Hosted collaboration.
- Advanced observability and evaluation.
- Rust-powered components where profiling demonstrates meaningful value.

Features must not be marked complete until implemented and tested.

---

## 17. Architecture Decision Records

Detailed decisions will be maintained under `docs/adr/`.

Initial ADR index:

| ADR | Decision |
|---|---|
| ADR-001 | Modular Monolith |
| ADR-002 | Python and FastAPI Backend |
| ADR-003 | React and TypeScript Frontend |
| ADR-004 | PostgreSQL and pgvector |
| ADR-005 | PostgreSQL-backed Job Queue |
| ADR-006 | Separate Worker Container |
| ADR-007 | SSE with Polling Fallback |
| ADR-008 | Local-first AI Runtime |
| ADR-009 | Hybrid Retrieval |
| ADR-010 | AST and Tree-sitter |
| ADR-011 | NetworkX Graph Engine |
| ADR-012 | Security Scanner Integrations |
| ADR-013 | Shared Repository Safety Gate |
| ADR-014 | Incremental Repository Indexing |
| ADR-015 | Evidence-grounded LLM Responses |
| ADR-016 | Explicit Cloud Synchronisation Consent |
| ADR-017 | Resource-aware Task Execution |

---

## 18. Architecture Status

The initial architecture has been reviewed and approved.

This document describes the intended architecture, not completed implementation.

Implementation decisions may evolve through documented architecture reviews and ADR updates.

Significant features must follow the architecture review workflow before implementation.

The project prioritises correctness, security, maintainability, and evidence-backed results over superficial feature count.

---

**Vericore — Codebase Security, Backed by Evidence.**
