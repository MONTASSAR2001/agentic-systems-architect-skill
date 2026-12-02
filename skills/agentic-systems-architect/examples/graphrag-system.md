# Example: Incident Impact Analysis (justified graph, structured-first)

Demonstrates: GraphRAG passing its gate, preferring a structured graph from systems of record over LLM extraction, hybrid graph + text retrieval, validated query generation.

## Request
"SREs ask questions like 'If the payments-db cluster degrades, which customer-facing services and which enterprise customers are affected?' and 'Which past incidents involved services that depend on auth-gateway, and what fixed them?'. We have a CMDB (services, dependencies, owners, customers), 6 years of postmortems (~9,000 docs), and runbooks."

## Requirements
| # | Requirement | Status |
|---|---|---|
| R1 | Multi-hop dependency/impact questions (variable depth, up to ~6 hops) | Confirmed |
| R2 | Questions combining dependencies with postmortem knowledge | Confirmed |
| R3 | Answers show the dependency path and cite postmortems | Confirmed |
| R4 | ~3,000 services, ~15,000 dependency edges; CMDB updates daily | Confirmed |
| R5 | ~200 SRE users; low QPS; p95 < 10s acceptable | Assumed |

## Gate check
- Multi-hop, variable-depth traversal is the core question class (R1) -> a graph is justified.
- Relationships **already exist as structured data** (CMDB) -> load them directly; do not LLM-extract dependencies from text.
- Postmortems are unstructured -> hybrid text retrieval, linked to graph nodes by entity linking on service names.
- Microsoft-style community summarization: rejected for v1 - no corpus-wide "themes" requirement; revisit if SREs need trend analysis across all postmortems.

## Storage decision
- Option A: Postgres tables + recursive CTEs. Option B: graph database.
- Pilot measurement (illustrative): 6-hop impact queries with path output were slow and hard to express in recursive CTEs as the graph grew. Chosen: graph database for the dependency graph; Postgres remains the store for postmortem chunks and app data. Record: added one datastore, owned by the platform team, nightly sync from CMDB, read-only role for the app.

## Architecture
```mermaid
flowchart LR
  CMDB[CMDB nightly export] --> L[Loader: upsert services, deps, customers]
  L --> G[(Graph DB)]
  PM[Postmortems] --> I[Ingestion: chunk, link service mentions to CMDB IDs]
  I --> PG[(Postgres: chunks + pgvector + FTS + entity links)]
  Q[Question] --> P[Planner: classify + link entities]
  P -->|impact / dependency| TQ[Template queries or validated Text2Cypher]
  TQ --> G
  P -->|past incidents / fixes| HR[Hybrid search filtered by linked service IDs]
  HR --> PG
  TQ & HR --> S[Synthesizer: paths + cited postmortems]
```

## Query safety
Prefer parameterized **template queries** for the top question types (impact radius, upstream dependencies, owners); fall back to Text2Cypher only for other questions, validated: parses, read-only clauses only, allowed labels/relations, `LIMIT` required, 5s timeout, read-only DB role. Failed validation -> one repair -> hybrid text answer with a notice.

## Consistency
Nightly CMDB sync is the source of truth; edges not present in the export are removed. Entity links in postmortems store the service ID and the matched surface string; unresolved mentions are logged for alias curation.

## Evaluation
- 60 impact questions with gold paths computed directly from the CMDB (deterministic ground truth): path recall 100% target.
- 80 incident questions with relevant postmortem IDs: recall@10 >= 0.9.
- Baseline comparison: hybrid RAG alone on the same 140 questions (expected to fail most multi-hop impact questions) - keeps the graph honest.
- Text2Cypher: 40 questions with expected results; validator rejection tests (write clauses, missing LIMIT).
