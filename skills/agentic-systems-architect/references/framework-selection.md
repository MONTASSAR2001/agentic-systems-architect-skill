# Framework and Technology Selection

No framework is the default - including "no framework", which must also earn its place against the requirements. Pick the smallest stack that satisfies them.

**Facts below were checked against official sources on 2026-12-01 and will drift.** Before writing code against any library: check the installed version, read its current docs/changelog, and prefer its official examples over memory. Never use an API you have not verified exists in that version.

## Contents
- Selection method
- Agent and orchestration frameworks
- RAG and data frameworks
- Protocols
- Vector stores, search, graph stores
- Models, embeddings, rerankers, inference
- Verify-before-use protocol

## Selection method

1. List the capabilities the requirements actually need: durable checkpoints? HITL interrupts? parallel graph execution? typed outputs? multi-provider? tracing? retrieval connectors?
2. Check whether the provider SDK + ~100 lines of your own code covers them. If yes, that is the baseline candidate.
3. Shortlist at most 2-3 frameworks that cover the gap. Score them:

| Criterion | Weight (example) | Candidate A | Candidate B | Plain SDK |
|---|---:|---|---|---|
| Architectural fit (does it model *this* control flow naturally?) | 25 | | | |
| Reliability features needed (checkpoints, retries, timeouts) | 15 | | | |
| Complexity / abstraction weight | 15 | | | |
| Maintainability, API stability, ecosystem maturity | 15 | | | |
| Performance overhead | 5 | | | |
| Operational requirements (servers, platforms) | 10 | | | |
| Vendor lock-in / portability | 10 | | | |
| Team familiarity / developer experience | 5 | | | |

4. Prototype the riskiest flow in the top candidate before committing. Record the decision.

## Agent and orchestration frameworks

| Technology | What it is (verified framing) | Strong fit | Weak fit / cautions |
|---|---|---|---|
| **LangGraph** | Low-level graph/state-machine orchestration with checkpointers, interrupts (HITL), streaming; v1.0 released Oct 2025 | Stateful, long-running, resumable workflows and agents; explicit control flow | Simple linear pipelines (overhead); learning curve |
| **LangChain** (v1) | `create_agent` built on LangGraph, middleware as the extension point; replaces LangGraph's deprecated `create_react_agent` prebuilt | Fast tool-calling agents with many integrations | Avoid deprecated pre-1.0 chains/agents in new code |
| **OpenAI Agents SDK** | Lightweight agents with tools, handoffs, guardrails, sessions, built-in tracing (tracing exports to OpenAI by default; can be disabled or redirected) | Small agent systems, handoff-style routing | Tracing defaults when not using OpenAI; check guardrail coverage of handoffs in current docs |
| **Microsoft Agent Framework** | Successor to AutoGen and Semantic Kernel; .NET and Python | Microsoft/.NET/Azure-centric teams | Verify feature maturity per language |
| **AutoGen** | Now in maintenance mode (bug/security fixes, no new features); migration guide to Agent Framework exists | Existing AutoGen systems only | Do not start new projects on it |
| **CrewAI** | Crews (role-based autonomous agents) + Flows (event-driven, stateful orchestration) | Teams wanting role-based agents within controlled Flows | Role-play multi-agent where one agent suffices |
| **PydanticAI** | Type-safe agent framework built around Pydantic validation, model-agnostic | Typed outputs, dependency injection, Python teams valuing types | Verify graph/durable-execution integrations in current docs |
| **Claude Agent SDK** | The Claude Code agent harness as a library (tools, subagents, context management) | Agents that operate on files/shell/code similar to Claude Code | Claude-specific |
| **Google ADK** | Google's Agent Development Kit | Google Cloud / Gemini-centric stacks | Verify current language support |
| **DSPy** | Declarative LM programs with optimizers that tune prompts/few-shot from data | Pipelines with a metric and data to optimize against | Not an orchestration/runtime layer; needs eval data |
| **Durable workflow engines** (e.g., Temporal, DBOS, cloud step functions) | General durable execution with retries, timers, resumption | Long-running, side-effecting workflows needing strong guarantees | Extra infrastructure for short request/response apps |
| **Plain provider SDK + your code** | Direct API calls, your loop | Single agent or short workflows; maximum control and transparency | You own retries, tracing, state - keep it small |

## RAG and data frameworks

| Technology | Strong fit | Cautions |
|---|---|---|
| **LlamaIndex** | Ingestion connectors, indexing abstractions, query engines; event-driven Workflows | Abstraction depth; pin versions |
| **Haystack** (2.x) | Explicit, typed pipeline components for retrieval/QA in production | Fewer agent features than agent-first frameworks |
| **LangChain** retrievers/loaders | Broad integration catalog | Use only the pieces needed |
| **Plain code + store SDK** | Small, well-understood pipelines | You own parsing/chunking utilities |

## Protocols

- **MCP (Model Context Protocol):** standard for exposing tools/resources/prompts to LLM hosts. Dated spec revisions; 2026-07-28 made the protocol stateless at the protocol layer, added/updated Tasks and authorization hardening, and deprecated Roots, Sampling, and Logging (per the official changelog). Verify the revision your SDK and host support.
- **Agent-to-agent protocols** (e.g., A2A): consider only when agents are owned by different teams/vendors and must interoperate across process boundaries.

## Vector stores, search, graph stores

| Option | Choose when | Notes |
|---|---|---|
| **Postgres + pgvector** (+ full-text) | Postgres already in use; up to millions of vectors; need transactions/joins/ACL filters with vectors | HNSW/IVFFlat indexes; measure filtered-search recall |
| **OpenSearch / Elasticsearch** | Existing search cluster; strong BM25 + kNN hybrid | Operational weight if new |
| **Dedicated vector DBs** (e.g., Qdrant, Weaviate, Milvus, Pinecone) | Measured scale/QPS/filtering/multi-tenancy needs beyond existing stores; managed option desired | Another datastore to secure, back up, and keep consistent |
| **Embedded/local** (e.g., SQLite vector extensions, LanceDB, Chroma) | Local-first apps, prototypes, single-node tools | Check concurrency and durability for production |
| **Graph stores** | See [graphrag.md](graphrag.md) - Postgres tables first, graph DB when traversals demand it | |

## Models, embeddings, rerankers, inference

- **Generation models:** choose by eval on your tasks, then by latency and cost. Route easy steps to smaller/cheaper models; reserve the strongest model for hard reasoning steps. Keep the provider behind an interface; test fallbacks with the same eval.
- **Embeddings:** choose by retrieval eval on your corpus (see [advanced-rag.md](advanced-rag.md)).
- **Rerankers:** hosted reranking APIs or open cross-encoders; measure the precision gain vs latency added.
- **Inference:** hosted APIs by default. Self-host (e.g., vLLM-class servers) when data residency, measured volume economics, or latency/offline needs justify GPU operations. Local runners (e.g., Ollama) are good for development and offline tools.
- **Gateways** (e.g., LiteLLM-style proxies): add when you need centralized keys, quotas, routing across providers, or spend tracking for many services - not for a single service calling one provider.

## Verify-before-use protocol

1. `pip show <pkg>` / `npm ls <pkg>` / read the lockfile - know the exact version.
2. Read the official docs for that version (and the migration guide if the major version changed).
3. If docs are unclear, read the library source for the function signature.
4. Write a minimal smoke test that exercises the call before building on it.
5. Isolate framework calls behind your own interfaces so a breaking change touches one module.
6. Record the version and doc URL in the decision log.
