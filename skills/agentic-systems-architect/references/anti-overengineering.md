# Anti-Overengineering Engine

Use this file whenever a component is proposed, a design is reviewed, or the user asks "is this overkill?". Complexity is a cost paid on every change, incident, and onboarding. It must buy a stated requirement.

## Contents
- The escalation gate
- Component gates (justified / not justified / cheaper alternative)
- Red flags in requirements and designs
- The deletion test and complexity budget
- How to push back

## The escalation gate

Before adding a component, answer all four. If any answer is "none" or "maybe later", do not add it.

1. **Requirement:** which confirmed requirement does it serve?
2. **Failure of the simpler option:** what concretely fails with the next-simpler rung (measured, or a clear capacity/latency/security argument)?
3. **Cost:** what does it add in latency, money, operations (deploy, monitor, upgrade, back up, secure), and cognitive load?
4. **Exit:** how would we remove or replace it if wrong?

## Component gates

| Component | Justified when | Not justified when | Cheaper alternative |
|---|---|---|---|
| **Any LLM at all** | Unstructured language understanding/generation is core | Rules, search, or forms solve it | Conventional code, full-text search |
| **Agent (model-driven loop)** | Steps cannot be known in advance; path depends on intermediate observations | Steps are known; intent -> retrieve -> answer | Deterministic workflow with LLM steps |
| **Multi-agent** | Parallelizable breadth (many independent subtasks), context isolation for large/noisy subtasks, hard permission or trust boundaries, genuinely different models/tools per role | Roles are just prompt personas; tasks are sequential and share context; FAQ/support bots; "for modularity" | Single agent with good tools; workflow with parallel LLM calls |
| **Agent framework / orchestration library** | Needs durable checkpoints, HITL interrupts, complex graphs, or team already uses it | A loop of < ~50 lines of code covers it | Provider SDK + plain code |
| **Vector search** | Semantic matching over a corpus too large for the context window | Corpus fits in context (rough guide: < ~200k tokens, with prompt caching); exact/keyword lookups; structured data | Long-context prompt; BM25/full-text; SQL |
| **Dedicated vector database** | Measured scale/latency/filters exceed what the existing DB does well (often tens of millions of vectors, high QPS, heavy filtered ANN) | Thousands to low millions of chunks; Postgres or existing search engine already present | pgvector, OpenSearch/Elasticsearch kNN, SQLite extension for local |
| **Hybrid search** | Queries include identifiers, codes, names, rare terms alongside semantic questions | Purely conversational semantic queries, measured to be fine | Dense only (measure first) |
| **Reranker** | Measured precision@k problems, many near-duplicate candidates | Retrieval eval already meets targets; latency budget is very tight | Better chunking/metadata filters |
| **GraphRAG / knowledge graph** | Multi-hop relationship questions, corpus-wide "themes/summaries" questions, or relationships already exist as structured data | Flat document Q&A; small corpus; questions answerable from 1-3 chunks | Hybrid RAG + metadata; SQL joins over extracted entities |
| **Graph database** | Deep/variable-length traversals at scale, graph algorithms in the query path | A few hops over modest data | Postgres tables + recursive CTEs |
| **Long-term memory store** | Users expect cross-session personalization or the task spans sessions | Single-session tasks | Session history in the primary DB |
| **Semantic cache** | High repeat rate of paraphrased queries, measured; answers not user-specific | Personalized or permissioned answers; low repeat rate | Exact-match cache; provider prompt caching |
| **Redis** | Measured need: shared low-latency cache, rate limiting across instances, ephemeral pub/sub | Single instance; DB handles load | In-process cache; DB table |
| **Kafka / event streaming** | High-volume event streams, multiple independent consumers, replay requirements | A few background jobs | DB job table, managed simple queue |
| **Microservices** | Independent scaling profiles, isolation (security/fault), separate team ownership with independent deploys | Single team MVP; shared data model | Modular monolith with clean module boundaries |
| **Kubernetes** | Many services, autoscaling across heterogeneous workloads, an existing platform team, GPU scheduling for self-hosted models | Low traffic, one or two services | PaaS, serverless containers, a VM with a process manager |
| **Self-hosted models** | Data residency, cost at measured high volume, latency/offline requirements, customization | Prototype or low volume | Hosted API |
| **Fine-tuning** | Prompting + retrieval + examples measured insufficient; stable task with labeled data | Knowledge injection (use retrieval) | Better prompts, few-shot, RAG |

## Red flags

In designs: agents named after job titles with no distinct tools or data ("CEO agent", "QA agent" reviewing a one-paragraph answer); agents chatting freely until "consensus"; unbounded `while` loops; a vector DB, graph DB, cache, and queue in an MVP; "future-proof" multi-cloud abstractions; Kubernetes for one service; microservices sharing one database; a framework adopted for a 3-step pipeline; LLM used for arithmetic, sorting, or authorization.

In requirements: "make it agentic", "use multi-agent", "use GraphRAG" without a stated problem. Treat these as solution requests; recover the underlying requirement, then apply the gates. If the user still wants the advanced pattern (learning, demo, mandate), comply but record the trade-off.

## The deletion test and complexity budget

For each component, ask: *if we delete it, which requirement breaks?* If none, delete it.

Quick complexity score (lower is better; use to compare alternatives, not as an absolute):
- +1 per deployable service, datastore, external managed service, framework dependency
- +2 per model-driven loop (agent), +1 per additional agent
- +1 per asynchronous boundary (queue, event)
- +2 per component nobody on the team has operated before

Present the score of the chosen design next to at least one simpler alternative and say what the extra points buy.

## How to push back

Be direct and specific; offer the evolution path:

> "Multi-agent is not needed here: the FAQ flow is classify -> retrieve -> answer, all sequential and sharing one context. A single workflow with two LLM calls meets the 2s p95 target at roughly a third of the tokens. If you later add independent long-running research tasks, we can introduce a worker pool behind the same interface."

Rejecting a component is a decision: record it in the decision log with the trigger that would make it worth revisiting.
