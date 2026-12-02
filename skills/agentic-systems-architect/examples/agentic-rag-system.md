# Example: Engineering Support Assistant (agentic RAG across sources)

Demonstrates: routing simple questions to single-shot RAG, a bounded iterative loop for multi-source questions, evidence ledger, verification, abstention.

## Request
"Engineers ask questions that span internal docs, the issue tracker, runbooks, and a deployments API: 'Why did checkout latency regress last Tuesday and is there a known fix?' Simple questions ('how do I rotate my API key?') should be fast."

## Requirements
| # | Requirement | Status |
|---|---|---|
| R1 | Answer across 4 sources: docs, issue tracker, runbooks, deployments API | Confirmed |
| R2 | Multi-hop questions (find deploys -> find related issues -> find runbook fix) | Confirmed |
| R3 | Simple questions p95 < 4s; complex questions < 30s acceptable | Assumed |
| R4 | Every claim cited; say "not found" rather than guess | Confirmed |
| R5 | Issue tracker permissions must be respected | Confirmed |

## Selection
- **Single-shot hybrid RAG alone:** fails R2 (second query depends on first results) - shown on 30 pilot multi-hop questions (illustrative).
- **Agentic RAG with routing: chosen.** A router sends ~70-80% of traffic (single-source, single-hop - estimated from query logs) to single-shot RAG; only complex questions enter the iterative loop.
- **Multi-agent:** rejected - sub-queries are few and dependent (sequential), so parallel workers would add cost without reducing latency much. Independent sub-queries within a round run in parallel inside one agent.
- **GraphRAG:** rejected - relationships needed (deploy -> issue) come from API fields and issue links, queried directly.

## Control loop
```mermaid
flowchart TB
  Q[Question] --> R{Router - small model + rules}
  R -->|simple| S[Single-shot hybrid RAG over docs + runbooks]
  R -->|complex| PL[Planner: sub-questions + source per sub-question]
  PL --> RT[Retrieve: parallel tool calls]
  RT --> GR[Grade relevance - reranker score threshold]
  GR --> LD[Evidence ledger, dedupe by ID]
  LD --> SUF{Sufficient? new evidence? budget left?}
  SUF -->|no, round < 3| PL
  SUF -->|yes or limit| SY[Synthesize with evidence IDs]
  SY --> VF[Verify: IDs exist, quotes present, deploy times match API data]
  S --> VF
  VF --> OUT[Answer + citations or 'insufficient evidence' + what was searched]
```

Limits: 3 rounds, 8 tool calls, 30k tokens, 25s deadline; novelty stop when a round adds no evidence. On limit: answer only what is supported, list unanswered sub-questions.

## Tools (all read-only, user identity propagated)
`search_docs(query, product?)`, `search_runbooks(query, service?)`, `search_issues(query, service?, since?)` (tracker permissions enforced by the tracker API with the user's token), `list_deployments(service, since, until)`. Results normalized to `{id, source, title, text, url, timestamp}`.

## Security
Issue text and docs are untrusted; the loop has no write tools, no external network beyond these internal APIs, and output rendering strips external images/links not from allowlisted domains.

## Evaluation
- Router: 300 labeled historical questions; misroute rate of complex->simple < 5%.
- 120 golden questions (60 multi-hop) with gold evidence IDs: evidence recall, answer correctness vs reference, citation validity 100%, abstention on 20 unanswerable.
- Loop behavior: fake-model tests for round cap and novelty stop; distribution of rounds used in production (alert if share of limit hits doubles).
- Cost/latency: p95 per route measured separately; complex-route token distribution tracked.
