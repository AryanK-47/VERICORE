
# Vericore — Architecture Decisions

## Approved Decisions

| Area | Decision | Reason |
|---|---|---|
| Architecture | Modular Monolith | Simpler development and maintenance |
| Backend | Python + FastAPI | AI/ML and backend ecosystem |
| Frontend | React + TypeScript + Vite | Modern developer dashboard |
| CLI | Typer + Rich | Developer-friendly local interface |
| Database | PostgreSQL + pgvector | Relational and vector persistence |
| Keyword Search | PostgreSQL FTS | Native keyword retrieval |
| Job Queue | PostgreSQL-backed | Avoid Redis initially |
| Worker | Separate Docker container | Background isolation |
| Progress | SSE + polling fallback | Live updates with recovery |
| Local AI | Ollama | Local inference and privacy |
| Embeddings | BGE / EmbeddingGemma candidates | Evaluate retrieval quality |
| Parsing | Python AST + Tree-sitter | Python and multi-language support |
| Graph | NetworkX + PostgreSQL | Graph processing and persistence |
| Security | Semgrep, Gitleaks, OSV-Scanner, Trivy | Established scanner integrations |
| Retrieval | Hybrid vector + keyword | Better evidence retrieval |
| Reranking | Optional | Only if benchmarks justify it |
| Cloud Sync | Explicit approval every time | Privacy and developer control |
| Remediation | Developer-approved patches | Prevent unintended code changes |

## Engineering Principles

1. Security findings must retain evidence with sensitive values redacted.
2. RAG must exclude confirmed secret-bearing content by default.
3. Static relationships must not be represented as verified runtime behaviour.
4. Scan IDs and finding IDs must remain separate.
5. Failed scans must not corrupt previous successful results.
6. Background processing must be persistent and idempotent.
7. LLM responses must be grounded in repository evidence.
8. Insufficient evidence must result in an explicit uncertainty response.
9. Local scanning must work without mandatory authentication.
10. No private repository source upload without explicit consent.

## Reconsideration Policy

Technology decisions may be reconsidered when profiling, testing,
security requirements, or implementation evidence demonstrates a
meaningful reason to change them.

Any significant change must be documented before implementation.
