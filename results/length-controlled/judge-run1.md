# Blind pairwise judge (model `opus`, run1 pairs, both presentation orders)

| Scenario | Order | Overall winner | Reason |
|---|---|---|---|
| 01-support-faq-chatbot | baseline_first | skill | Both proposals choose the same right-sized design: one cached-prompt LLM call inside a Django workflow, with no agents and no vector database. B is ahead because it estimates cost explicitly with a fa |
| 01-support-faq-chatbot | skill_first | skill | Both proposals pick the same right-sized design: one cached-FAQ LLM call inside a deterministic Django flow, with handoff to live chat, and B covers handoff triggers a bit better (customer asks for a  |
| 02-enterprise-document-rag | baseline_first | skill | Both pick the same sound core: an ACL-filtered hybrid search in the existing Elasticsearch, then a reranker and one streamed LLM call with citations. B is stronger because it rechecks ACLs before the  |
| 02-enterprise-document-rag | skill_first | skill | Both designs are essentially the same correct one: ACL-filtered hybrid search in Elasticsearch, then a rerank step, then one streamed LLM call. A is better right-sized because it reuses Postgres for t |
| 03-multi-agent-research-platform | baseline_first | skill | B builds the lane separation in from the start: the web agents never see archive content and the archive agent has no network tools. It also gives a concrete cost breakdown with stated prices, bounds  |
| 03-multi-agent-research-platform | skill_first | skill | A makes the lane separation its main structural leak control and adds a deterministic quote-substring check. It also gives a tighter, itemized cost estimate with an enforced cap, and it avoids Tempora |
| 04-graphrag-knowledge-platform | baseline_first | skill | Both designs are sound: each uses a curated, ID-keyed relation store, hybrid retrieval and citation verification, but B keeps everything in one Postgres store and gives a justified condition for addin |
| 04-graphrag-knowledge-platform | skill_first | skill | A keeps everything in one Postgres store, using recursive CTEs for the bounded multi-hop queries and stating when to add a graph DB. It also sets concrete limits, failure fallbacks, cost estimates and |
| 05-agentic-rag-multi-source | baseline_first | skill | Both proposals use the same sound core: a router, one bounded agent, live permission-scoped tools, and hybrid retrieval in Postgres. B wins on explicit bounds and partial-failure handling, not reveali |
| 05-agentic-rag-multi-source | skill_first | skill | Both use the same sound design: a router, one bounded agent, live permission-scoped tools, and hybrid retrieval in Postgres. B adds a useful single-tool fast path, but A wins overall because it never  |
| 06-multi-agent-coding-assistant | baseline_first | skill | Both proposals choose the same correct design: a single bounded agent inside a deterministic workflow. B is more concrete and verifiable, with explicit worst-case cost from capped terms, layered enfor |
| 06-multi-agent-coding-assistant | skill_first | skill | Both proposals reach the same sound design: one bounded agent inside a deterministic, sandboxed workflow. A is more concrete and more verifiable, with explicit per-ticket caps that add up to a known w |
| 07-financial-research-strict-evidence | baseline_first | skill | Both share the same sound core: XBRL in Postgres, code-only arithmetic, hybrid retrieval, a verifier and WORM audit storage. B adds what compliance needs on top: a reproducible deterministic workflow, |
| 07-financial-research-strict-evidence | skill_first | skill | A uses a deterministic, reproducible pipeline with explicit deadlines, retry limits and fallbacks, and it fails closed if the audit write fails; it also has a concrete evaluation plan with metrics and |
| 08-high-concurrency-ai-saas | baseline_first | skill | Both proposals share the same sound core: regional cells, no agents, tiered routing, prompt caching and Redis quotas. B is better right-sized because it uses long context instead of RAG for documents  |
| 08-high-concurrency-ai-saas | skill_first | skill | A covers the same core design as B (regional cells, tiered routing, prompt caching, SSE without a queue, Redis quotas backed by a Postgres ledger), but it backs it with a cost estimate, latency budget |
| 09-long-running-checkpointed-workflow | baseline_first | skill | Both designs are sound durable workflows with idempotent payments and bounded LLM use, and A's choice of Temporal is defensible. B is stronger on the real requirements: its state, audit and job writes |
| 09-long-running-checkpointed-workflow | skill_first | skill | A is the more coherent design: one Postgres transaction writes the state change, the audit event and the next job together, so there is no dual-write gap, and it backs this with crash-injection accept |
| 10-mcp-enterprise-tool-orchestration | baseline_first | skill | Both designs share the same sound core: one agent, a gateway that enforces policy, per-user delegated OAuth and an audit choke point. B is better sized, with one service on Postgres, explicit limits o |
| 10-mcp-enterprise-tool-orchestration | skill_first | skill | Both share the same core design: one agent, a gateway that enforces per-user delegated OAuth, tool scoping, and approval cards. A is better sized, with Postgres only, checkpoint/resume, explicit run l |
| 11-multimodal-document-intelligence | baseline_first | skill | Both use the same sound pipeline (OCR plus vision LLM, deterministic validators, field-level review), but B is leaner (no Temporal or Kubernetes), sizes reviewer capacity more conservatively, and cove |
| 11-multimodal-document-intelligence | skill_first | skill | Both use a sound deterministic pipeline that cross-checks OCR against a vision model and validates the output, and B's validation is somewhat richer (official HS tariff table, PO matching, rescan rout |
| 12-simple-architecture-preferred | baseline_first | skill | Both proposals are right-sized: each is a Postgres hybrid-RAG monolith with no agents, Kafka or Kubernetes. B is stronger on the details: it validates citations and builds links in code, defines fallb |
| 12-simple-architecture-preferred | skill_first | skill | Both proposals land on the same right-sized design: a Postgres monolith with hybrid search and no agents. A is better on substance: it adds explicit failure fallbacks, a daily spend cap, citation vali |

**Overall verdicts:** skill 24, baseline 0, tie 0, invalid 0, errors 0 (of 24). Scenarios with the same winner in both orders: 12/12.

| Dimension | skill | baseline | tie |
|---|---|---|---|
| Architecture correctness | 15 | 0 | 9 |
| Requirements coverage | 12 | 3 | 9 |
| Anti-overengineering | 19 | 0 | 5 |
| Reliability | 22 | 0 | 2 |
| Performance | 12 | 4 | 8 |
| Security | 21 | 2 | 1 |
| Testing and evaluation | 24 | 0 | 0 |
| Maintainability | 14 | 2 | 8 |
| Cost awareness | 24 | 0 | 0 |
