
<div align="center">

# 🛡️ Vericore

### Codebase Security. Backed by Evidence.

**Understand your code. Uncover security risks. Trace the impact.**

An open-source, local-first platform combining deterministic security analysis, code intelligence, repository graphs, and evidence-grounded AI.

<br/>

[Architecture](ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Security](SECURITY.md) · [Contributing](#contributing)

<br/>

</div>

---

## The Problem

Modern codebases are becoming increasingly complex.

Developers work with thousands of files, interconnected modules, third-party dependencies, and security risks that are difficult to understand in isolation.

Traditional security scanners can identify vulnerabilities, but understanding their context, tracing related code, and determining potential impact often requires additional investigation.

AI coding assistants can explain code, but their answers aren't always grounded in complete repository evidence.

**Vericore aims to connect these missing pieces.**

## What is Vericore?

Vericore is a local-first Codebase Security & Intelligence Platform.

It brings together established security scanners and structural code analysis with repository-level intelligence and Retrieval-Augmented Generation (RAG).

Instead of treating security findings and code understanding as separate problems, Vericore builds a shared understanding of the repository and uses it to provide contextual, evidence-backed insights.

## Core Capabilities

> The following capabilities represent the product roadmap. Individual features are under development and are not yet generally available.

| Capability | What it aims to do |
|---|---|
| 🔍 Security Intelligence | Integrate established scanners and consolidate findings |
| 🧠 Code Intelligence | Understand files, symbols, imports and static relationships |
| 🕸️ Repository Graph | Connect code entities and explore their relationships |
| 📚 Evidence-grounded RAG | Retrieve relevant repository context for developer questions |
| ⚡ Hybrid Retrieval | Combine semantic and keyword search |
| 🤖 AI Orchestration | Generate explanations using retrieved evidence and controlled tools |
| 🎯 Impact Analysis | Identify potentially affected components and files |
| 🔧 AI Remediation | Propose patches with developer approval |

## Why Vericore?

Vericore is not another AI code review chatbot or a replacement for established security scanners.

Its approach is built around a few important principles:

### 01 — Deterministic security analysis

Use established security tools for detection rather than relying on an LLM to invent vulnerabilities.

### 02 — Understand the codebase

Use AST parsing, Tree-sitter and repository relationships to build structural code intelligence.

### 03 — Evidence before answers

AI responses should reference relevant repository paths and line ranges. If evidence is insufficient, Vericore should say so.

### 04 — Privacy by default

Repository analysis happens locally. Private source code is never uploaded by default.

### 05 — Developer stays in control

AI-generated remediation is a proposal, not an automatic modification. Developers approve changes before application.

---

## How It Works

```mermaid
flowchart TD
    A["Developer Repository"]
    B["Repository Discovery & Inventory"]
    C["Classification & Secret Safety Gate"]

    D["Security Analysis"]
    E["Code Intelligence"]

    F["Security Scanners"]
    G["AST & Tree-sitter"]
    H["Repository Graph"]
    I["RAG & Hybrid Retrieval"]

    J["PostgreSQL + pgvector"]
    K["Local / Approved LLM Runtime"]
    L["Evidence-grounded Insights"]
    M["Developer Dashboard"]

    A --> B --> C
    C --> D
    C --> E

    D --> F
    E --> G --> H
    G --> I

    F --> J
    H --> J
    I --> J

    J --> K --> L --> M
```

The security and code intelligence pipelines share repository discovery and safety classification, then perform their respective analysis independently.

---

## Technology Stack

| Layer | Technologies |
|---|---|
| Backend | Python, FastAPI, Pydantic |
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Database | PostgreSQL, pgvector |
| Code Parsing | Python AST, Tree-sitter |
| Graph Processing | NetworkX |
| Security Analysis | Semgrep, Gitleaks, OSV-Scanner, Trivy |
| AI Runtime | Ollama |
| Retrieval | Embeddings, PostgreSQL FTS, Hybrid Search |
| Background Jobs | PostgreSQL-backed job queue |
| Infrastructure | Docker, Docker Compose |

Technology choices may evolve based on benchmarks and implementation evidence.

## Privacy & Security

Privacy is a core architectural requirement, not an optional setting.

- 🏠 Local repository analysis by default.
- 🔐 No mandatory account for local scanning.
- 🚫 No private source-code upload by default.
- ✋ Explicit developer approval for every cloud synchronisation.
- 🧹 Confirmed secret-bearing content excluded from RAG by default.
- 🛡️ Secret values redacted from displayed security evidence.
- 👨‍💻 Developer approval required before applying AI-generated patches.

## Project Architecture

Vericore follows a **Modular Monolith** architecture.

The API and background worker run in separate containers while sharing the same application modules and persistence layer.

Key architectural decisions include:

- PostgreSQL as the primary persistence layer.
- pgvector for vector storage and retrieval.
- Persistent background jobs with retries and idempotency.
- SSE with polling fallback for progress updates.
- Incremental repository indexing.
- Local AI inference through Ollama.
- Resource-aware execution.

Read the [Architecture Documentation](ARCHITECTURE.md) for the complete design.

---

## Development Roadmap

**MVP Target: January 8, 2027**

| Phase | Focus | Status |
|---|---|---|
| Foundation | Architecture and project setup | 🟡 In progress |
| Backend | API and database foundation | ⚪ Planned |
| Ingestion | Repository discovery and indexing | ⚪ Planned |
| Security | Scanner integration | ⚪ Planned |
| Intelligence | AST and repository graph | ⚪ Planned |
| RAG | Embeddings and hybrid retrieval | ⚪ Planned |
| AI | Evidence-grounded orchestration | ⚪ Planned |
| Dashboard | Frontend integration | ⚪ Planned |
| Release | Testing and deployment | ⚪ Planned |

Follow [ROADMAP.md](ROADMAP.md) for development milestones.

## Getting Started

Vericore is currently under development. Installation and usage instructions will be published once the first working implementation is available.

The planned local setup includes:

- Ubuntu / Linux / WSL2
- Python 3.12+
- Docker and Docker Compose
- Node.js for frontend development
- PostgreSQL with pgvector

Installation commands will be added after the initial application foundation is implemented and verified.

## Contributing

Vericore is intended to be an open-source project built with developer contributions.

Contribution guidelines, issue templates, and development setup instructions will be added as the project matures.

Before proposing significant architectural changes, please review the existing [architecture](ARCHITECTURE.md).

## License

Licensed under the [Apache License 2.0](LICENSE).

---

<div align="center">

### Built for developers who want to understand their code, not just scan it.

**Vericore**

*Codebase Security, Backed by Evidence.*

</div>
