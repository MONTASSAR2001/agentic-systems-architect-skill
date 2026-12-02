# Blind pairwise judge (model `opus`, run1 pairs, both presentation orders)

| Scenario | Order | Overall winner | Reason |
|---|---|---|---|
| 01-support-faq-chatbot | baseline_first | skill | Both proposals choose the same right-sized design: a single cached-context LLM call inside Django, with no agents and no vector DB. B wins on depth, adding cold-cache latency analysis, provider token- |
| 01-support-faq-chatbot | skill_first | skill | Both proposals reach the same right-sized design: one cached-context LLM call inside Django, with no agents and no vector DB. A is stronger on the details that matter, including cold-cache latency, pr |
| 02-enterprise-document-rag | baseline_first | skill | Both proposals use the same sound core design: a fixed workflow running ACL-filtered hybrid search on the existing Elasticsearch, then a reranker and one streamed LLM call. B adds things A lacks: fail |
| 02-enterprise-document-rag | skill_first | skill | Both proposals make the same core choice: a fixed workflow doing hybrid search with ACL filters on the existing Elasticsearch. A goes further with a stage-by-stage latency budget, fail-closed ACL re-c |
| 03-multi-agent-research-platform | baseline_first | skill | A contradicts itself on leak prevention: it gives each worker both archive and web tools, then claims archive and web workers are separate. B builds that separation into two agents, one with no networ |
| 03-multi-agent-research-platform | skill_first | skill | In B's pipeline, each research worker has both archive and web tools, which contradicts its own context-isolation claim. A keeps the two apart with separate archive and web agents, then adds a code-le |
| 04-graphrag-knowledge-platform | baseline_first | skill | Both proposals share the same sound core: Postgres, curated edges, typed tools and a single bounded agent. B is stronger because it adds explicit limits and failure modes, a deterministic validator, p |
| 04-graphrag-knowledge-platform | skill_first | skill | Both proposals use the same sound core: curated relational edges in Postgres, vetted typed tools, hybrid retrieval and a citation verifier. A is stronger because its provenance validation is determini |
| 05-agentic-rag-multi-source | baseline_first | skill | Both share the same sound core: a fast router, one bounded agent, access scoping and citation checks enforced in code, and parameterized warehouse queries. B is stronger because it adds explicit per-p |
| 05-agentic-rag-multi-source | skill_first | skill | Both proposals use the same sound core: a router for simple questions, a single bounded agent, live typed tools, scoping in code and a citation validator. A is better because it adds explicit per-path |
| 06-multi-agent-coding-assistant | baseline_first | skill | Both reach the same correct core design (a deterministic workflow with one bounded agent and infrastructure-enforced guardrails). B adds concrete bounds, a golden-set evaluation, security tests, flaky |
| 06-multi-agent-coding-assistant | skill_first | skill | Both proposals choose the same correct design: one bounded agent inside a deterministic workflow, with security enforced in infrastructure. A is stronger because it gives concrete bounds, failure and  |
| 07-financial-research-strict-evidence | baseline_first | skill | Both proposals share the same core design: numbers from XBRL computed in code, hybrid retrieval, a verifier, and WORM audit storage. B is better because it handles missing information per requested da |
| 07-financial-research-strict-evidence | skill_first | skill | Both designs share the same core, a deterministic workflow with XBRL in SQL, hybrid retrieval and a verifier, but A goes further on the details: per-slot abstention, explicit limits and statuses, hash |
| 08-high-concurrency-ai-saas | baseline_first | skill | Both proposals share the same sound core: regional cells, a thin gateway, tiered routing, pgvector hybrid retrieval and exact-match caching only. B goes further with capacity math that identifies prov |
| 08-high-concurrency-ai-saas | skill_first | skill | Both proposals choose nearly the same right-sized design: regional cells, a thin gateway, tiered routing, pgvector with hybrid retrieval, and no agents. A wins overall because it checks capacity with  |
| 09-long-running-checkpointed-workflow | baseline_first | skill | Both pick the same sound core: a durable workflow engine, deterministic routing, payment idempotency and an append-only audit log. B is stronger because it separates workflow history from the complian |
| 09-long-running-checkpointed-workflow | skill_first | baseline | B goes further on the hard correctness guarantees: it uses the claim ID as the workflow ID to block duplicate submissions, starts workflows through a transactional outbox, ties each approval to a spec |
| 10-mcp-enterprise-tool-orchestration | baseline_first | skill | Both designs share the same sound core: a deterministic gateway, per-user OAuth, and sandboxed community servers. B adds the concrete controls A lacks: approvals bound to an argument hash, a hash-chai |
| 10-mcp-enterprise-tool-orchestration | skill_first | skill | Both proposals have the same strong core: per-user delegated OAuth, a deterministic gateway, and a fail-closed audit, and B adds useful extras such as OPA policy and taint tracking. A is better fitted |
| 11-multimodal-document-intelligence | baseline_first | skill | B treats the 8-reviewer capacity as a hard design limit and escalates documents to review 75 minutes after receipt instead of ever auto-posting them. It also normalises number and date formats across  |
| 11-multimodal-document-intelligence | skill_first | skill | A is the right size for the load (a Postgres queue, a modular monolith, an outbox for idempotent posting) and sets clear bounds: explicit deadline escalation that never auto-posts, defences against pr |
| 12-simple-architecture-preferred | baseline_first | skill | Both right-size the design to one Postgres-backed monolith with hybrid RAG. B adds clear bounds, citation validation, fallback behavior, security posture, a measurable evaluation plan with acceptance  |
| 12-simple-architecture-preferred | skill_first | skill | Both are right-sized Postgres hybrid-RAG workflows, but A adds concrete bounds (call caps, deadlines, spend caps, degraded fallbacks), citation validation, prompt-injection reasoning, and a measurable |

**Overall verdicts:** skill 23, baseline 1, tie 0, invalid 0, errors 0 (of 24). Scenarios with the same winner in both orders: 11/12.

| Dimension | skill | baseline | tie |
|---|---|---|---|
| Architecture correctness | 17 | 1 | 6 |
| Requirements coverage | 20 | 1 | 3 |
| Anti-overengineering | 19 | 1 | 4 |
| Reliability | 23 | 1 | 0 |
| Performance | 15 | 1 | 8 |
| Security | 23 | 0 | 1 |
| Testing and evaluation | 24 | 0 | 0 |
| Maintainability | 18 | 0 | 6 |
| Cost awareness | 20 | 3 | 1 |
