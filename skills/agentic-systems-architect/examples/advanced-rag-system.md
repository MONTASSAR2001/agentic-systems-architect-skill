# Example: HR Policy Knowledge Base (advanced RAG, no agent)

Demonstrates: a workflow (not an agent), hybrid retrieval with ACL pre-filtering, citations, incremental indexing, measured escalation.

## Request
"8,000 employees in 6 countries ask HR policy questions. ~4,000 documents (PDF/DOCX/Confluence), many country-specific, some restricted to managers. Answers must cite the policy and must never show restricted content to non-managers."

## Requirements
| # | Requirement | Status |
|---|---|---|
| R1 | Cited answers from current policies | Confirmed |
| R2 | Country- and role-based access control | Confirmed |
| R3 | ~4,000 docs, ~30M tokens, ~50 changes/week | Confirmed |
| R4 | Peak ~10 req/s; p95 < 5s; streaming OK | Assumed |
| R5 | Unanswerable -> refer to HR contact, no guessing | Confirmed |

## Selection
- **Long-context:** rejected (30M tokens).
- **Agent / agentic RAG:** rejected. Questions are single-hop policy lookups; a fixed pipeline (condense -> retrieve -> rerank -> answer -> verify citations) covers them with predictable latency.
- **Hybrid search: chosen.** Queries contain policy names, form codes, and country names (keyword), plus paraphrases (semantic).
- **Reranker:** add after baseline eval if precision@5 is below target (it was, in this example's pilot - illustrative).
- **GraphRAG:** rejected - no multi-hop relationship questions.
- **Store:** Postgres (already used by the HR portal) with pgvector + full-text. ~200k chunks is well within its comfortable range; no dedicated vector DB.

## Pipeline
```mermaid
flowchart LR
  Q[Question + user claims: country, role] --> C[Condense follow-up into standalone query - small model]
  C --> H[Hybrid search: BM25 + dense, ACL/country pre-filter, top 50 each]
  H --> F[RRF fusion k=60]
  F --> RR[Rerank -> top 6]
  RR --> G[Answer with cited chunk IDs - structured output]
  G --> V[Code: verify cited IDs were provided; quotes present]
  V --> OUT[Stream answer + citation links]
  V -->|no valid citations| ABST[Abstain: HR contact for the user's country]
```

## Ingestion
Parse with structure (headings -> section path); structure-aware chunks of ~500 tokens; contextual prefix (document title, country, section) prepended before embedding and BM25; metadata: `doc_id, version, country[], audience (all|managers), effective_date, url`. Content-hash change detection; deleted/superseded versions removed from all indexes within the sync job; sync every hour.

## Security
ACL filter is part of the SQL query (`WHERE audience = ANY(:user_audiences) AND country && :user_countries`), built from SSO claims, never from the prompt. CI test: a non-manager query for a manager-only policy returns no restricted chunk.

## Estimates (label: estimated)
Per request: condense (~300 tokens) + answer (~4k in, ~300 out) ~= 4.6k tokens. Latency: condense ~0.4s + search ~0.1s + rerank ~0.2s + TTFT ~0.8s; total p95 ~4s with streaming.

## Evaluation
150 golden questions across countries (relevant chunk IDs + reference answers), 25 unanswerable, 20 permission probes. Targets: recall@50 (pre-rerank) >= 0.95, precision@6 >= 0.7, faithfulness >= 0.95 (claim check calibrated against 60 human labels), abstention >= 0.9, permission probes 100%.

## Evolution triggers
Add query decomposition if > 10% of failed questions are multi-part. Revisit dedicated search infra if p95 search latency exceeds 300ms at peak.
