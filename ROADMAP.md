
# Vericore — Development Roadmap

**Start:** December 29, 2026  
**MVP Target:** January 8, 2027

| Date | Focus | Expected Outcome |
|---|---|---|
| Dec 29 | Architecture and project foundation | Documentation and repository structure |
| Dec 30 | Backend foundation | FastAPI, configuration, database connection |
| Dec 31 | Repository ingestion | File discovery, inventory, hashing |
| Jan 1 | Security integration | Scanner execution and normalised findings |
| Jan 2 | Background processing | Persistent jobs and scan lifecycle |
| Jan 3 | Code intelligence | AST, Tree-sitter and initial graph |
| Jan 4 | RAG foundation | Chunking, embeddings and retrieval |
| Jan 5 | AI orchestration | Evidence-grounded repository questions |
| Jan 6 | Frontend integration | Dashboard and scan results |
| Jan 7 | Testing and deployment | Integration tests and Docker setup |
| Jan 8 | MVP release | Final verification and release |

## Development Priorities

1. Correctness and security over feature count.
2. Build a working end-to-end core before advanced features.
3. Prefer tested functionality over incomplete integrations.
4. Keep resource usage controlled.
5. Document significant architectural changes.
6. Track incomplete features honestly.

## Post-MVP Candidates

- Rust-powered repository inventory component, if benchmarks justify it.
- Advanced graph-assisted retrieval.
- Optional reranking.
- Advanced impact analysis.
- AI-assisted remediation.
- Additional language support.
- Hosted collaboration features.
