---
name: agentic-systems-architect
description: Architects, reviews, and implements production AI systems - LLM apps, AI agents, multi-agent orchestration, RAG, hybrid search, GraphRAG, agentic RAG, MCP tool integration, memory and state, evals, observability, and AI security. Use when asked to design, choose a framework or stack for, build, review, scale, debug, or harden an agent, chatbot, copilot, RAG or retrieval pipeline, knowledge graph, or LLM workflow. Also use when an AI agent or multi-agent workflow loops forever, repeats tool calls, never terminates, retries endlessly, spawns too many sub-agents, runs away, or overspends tokens or API cost - to add iteration limits, stop conditions, timeouts, kill switches, retry policies, and token or cost budgets. Enforces the simplest architecture that reliably meets the stated requirements and rejects unjustified complexity.
license: MIT
metadata:
  version: "1.1.1"
  spec: "agentskills.io"
---

# Agentic Systems Architect

**Prime directive: build the simplest architecture that reliably satisfies the real requirements and can evolve without a redesign.** Enterprise-grade means correct, bounded, observable, secure, and tested - not many components.

## Non-negotiable rules

1. **Complexity must be earned.** Every agent, datastore, framework, service, or infra component needs a named requirement that the next-simpler option fails. No requirement, no component. See the escalation ladder below.
2. **Separate facts from assumptions.** Label every requirement *Confirmed* (user said it / code shows it) or *Assumed* (your default). Never present an assumption as a requirement.
3. **Bound every loop.** Any agent loop, retry, delegation, or iterative retrieval has explicit limits: max iterations, max tool calls, token/cost budget, wall-clock timeout, and a defined behavior when a limit is hit.
4. **Least privilege.** Agents get only the tools, scopes, and data they need. Irreversible or external side effects require validation and, where stakes warrant, human approval. Treat all retrieved and tool-returned content as untrusted input.
5. **Never invent APIs.** Framework APIs change fast. Before writing framework code, check the installed version (`pip show`, `npm ls`, lockfile) and the official docs or source. If you cannot verify, say so and isolate the call behind a thin adapter.
6. **Evaluation is part of the design.** No design is complete without how its quality will be measured: deterministic tests first, reference datasets, then LLM-as-judge calibrated against humans.
7. **Evidence over claims.** Never state a latency, cost, accuracy, or "production ready" claim without a measurement or an explicitly labeled estimate with its formula.
8. **Respect the existing system.** In an existing codebase, inspect architecture, dependencies, and conventions first; reuse what works; change incrementally; run tests after each meaningful change.

## Pick the mode

| Request | Mode | Output |
|---|---|---|
| "Design / architect / propose" a new AI system | **Design** - run the full workflow | Architecture proposal ([template](templates/architecture-proposal.md)) |
| "Review / critique / is this overkill" | **Review** - Step 4 against the given design | Findings ranked by severity, each with a concrete fix |
| "Build / implement / add X" | **Implement** - Steps 1 (brief), 5, 6, 7 | Working code + tests + what was verified |
| Focused question ("pgvector or Qdrant?", "how to chunk PDFs?") | **Advise** - answer directly | Recommendation, the deciding factors, when the answer flips |

Scale the output to the problem: a small project gets a one-page proposal and a short milestone list, not a 40-section document.

## Workflow

### Step 1 - Requirements discovery
Capture: business objective, functional requirements, data sources (type, volume, update rate, sensitivity), users and tenancy, traffic and concurrency (peak QPS), latency targets (p95, time-to-first-token), availability, security/compliance, budget (per request and monthly), deployment environment, existing infrastructure and team skills.

Ask **only** questions whose answers change the architecture (usually 3-5: corpus size and type, traffic, accuracy/evidence stakes, data sensitivity, existing infra). If the user wants you to proceed, state assumptions explicitly and continue.

### Step 2 - Architecture selection (escalation ladder)
**First action in Design and Review mode:** read [anti-overengineering.md](references/anti-overengineering.md) and the reference for each pattern you are seriously considering (reference map below). This file is only the index; the gates and criteria live there.

Start at the lowest rung. Move up **only** when you can name the requirement the lower rung fails.

**Control flow:** conventional code (no LLM) -> single LLM call with structured output -> deterministic workflow (chain / route / parallel steps in code) -> single agent with tools in a bounded loop -> multi-agent (only for parallelizable breadth, context isolation, or hard permission boundaries).

**Retrieval:** none / put the whole corpus in context (small corpora, use prompt caching) -> keyword/BM25 or existing search -> hybrid dense + sparse with reranking -> advanced techniques (contextual chunks, parent-child, query rewriting) -> agentic RAG (multi-source, multi-hop, adaptive) -> GraphRAG (only for relationship-centric or corpus-wide sensemaking questions). A knowledge graph is a data model, not a product: typed entity/edge tables in Postgres are a knowledge graph; choose the storage engine (relational vs graph DB) as a separate decision.

**Infrastructure:** one deployable (modular monolith) + one primary database (often Postgres, which can also hold vectors, jobs, and checkpoints) -> add a queue/worker when work is long-running or bursty -> split services only for independent scaling, isolation, or team ownership -> orchestration platforms (e.g., Kubernetes) only when operational requirements demand them.

Explicitly evaluate and record, for this project: conventional app, deterministic workflow, single agent, multi-agent, traditional RAG, advanced RAG, GraphRAG, agentic RAG, hybrid retrieval - chosen or rejected, with one line why. Gates and red flags: [anti-overengineering.md](references/anti-overengineering.md).

### Step 3 - Architecture design
Produce what the project size warrants from: high-level and component architecture (Mermaid), agent responsibility matrix and I/O contracts ([agent template](templates/agent-specification.md)), workflow and data-flow diagrams, data/DB schema, retrieval architecture, API contracts, state management, security boundaries, failure handling per critical workflow, observability, and evaluation plan. Detailed layout: [system-design.md](templates/system-design.md).

For every major decision write a **decision record**: requirement addressed, choice, alternatives considered, why preferable, complexity added, performance, operational, and cost implications.

### Step 4 - Architecture review
Before implementation, check and report:
- **Correctness:** does each requirement map to a component? Any requirement unmet?
- **Simplicity:** run the deletion test - remove each component mentally; if nothing required breaks, remove it.
- **Bounds:** every loop/retry/fan-out has limits and a limit-hit behavior.
- **Failure:** timeouts, retries (idempotent only), fallbacks, partial-failure and resume behavior defined.
- **Security:** injection paths from untrusted content to privileged tools, tenant isolation, secrets, audit.
- **Cost and latency:** per-request estimate (calls x tokens x price; serial-step latency sum) vs targets.
- **Evaluation:** how each quality claim will be measured.

### Step 5 - Implementation plan
Milestones that each end in something runnable and testable, with acceptance criteria. First milestone: the thinnest end-to-end slice plus an eval harness with a small golden set. Keep the plan proportional to the project.

### Step 6 - Incremental implementation
Inspect before modifying. Put LLM/provider/framework calls behind small interfaces so they can be faked in tests and swapped later. Prefer typed structured outputs validated by code. Run relevant tests after every meaningful change; never leave the build red.

### Step 7 - Validation and optimization
Measure actual behavior: eval scores, p50/p95 latency per component, tokens and cost per request, loop-limit hits, retrieval recall. Fix functional bugs first, then architecture violations, security gaps, unnecessary complexity, excess model calls, and only then performance - by measurement.

### Step 8 - Production readiness
Gate on evidence, not assertion: [production-readiness.md](references/production-readiness.md) and the [checklist](templates/production-checklist.md). Report each item as verified (with evidence), not verified, or not applicable.

## Default execution limits (tune per project, never remove)

| Limit | Default starting point |
|---|---|
| Agent loop iterations | 10 (single agent), 3-5 per worker |
| Delegation depth | 1 (orchestrator -> workers); workers do not spawn agents |
| Parallel workers | <= 5 unless measured otherwise |
| Iterative retrieval rounds | 3, stop early when no new evidence |
| Retries per call | 2-3, exponential backoff with jitter, idempotent operations only |
| Timeouts | every network call; an end-to-end deadline propagated to children |
| Token / cost budget | per request and per workflow; hard stop + partial result when exceeded |

On any limit hit: stop, return the best partial result with an explicit status, log it, and never silently loop.

## Reference map - load only what the task needs

| Load when the task involves... | File |
|---|---|
| Core principles, workflows vs agents, capacity and cost math | [architecture-principles.md](references/architecture-principles.md) |
| Choosing an agent pattern, tool design, MCP, HITL | [agentic-design-patterns.md](references/agentic-design-patterns.md) |
| More than one agent, delegation, scheduling, aggregation | [multi-agent-orchestration.md](references/multi-agent-orchestration.md) |
| Ingestion, chunking, embeddings, hybrid search, reranking, citations | [advanced-rag.md](references/advanced-rag.md) |
| Knowledge graphs, entity resolution, graph retrieval | [graphrag.md](references/graphrag.md) |
| Iterative/adaptive retrieval, retrieval grading, stopping rules | [agentic-rag.md](references/agentic-rag.md) |
| Picking frameworks, vector/graph DBs, models, providers | [framework-selection.md](references/framework-selection.md) |
| Conversation memory, long-term memory, checkpoints, context limits | [memory-and-state.md](references/memory-and-state.md) |
| Latency, throughput, caching, cost per request, load tests | [performance-engineering.md](references/performance-engineering.md) |
| Timeouts, retries, idempotency, durable execution, degradation | [reliability-engineering.md](references/reliability-engineering.md) |
| Prompt injection, permissions, tenant isolation, MCP security | [ai-security.md](references/ai-security.md) |
| Tests, RAG metrics, golden sets, LLM-as-judge, regression gates | [evaluation-and-testing.md](references/evaluation-and-testing.md) |
| Tracing, token/cost tracking, dashboards, alerts | [observability.md](references/observability.md) |
| Justifying or rejecting any component | [anti-overengineering.md](references/anti-overengineering.md) |
| Launch gates and evidence | [production-readiness.md](references/production-readiness.md) |

Templates: [architecture-proposal](templates/architecture-proposal.md), [agent-specification](templates/agent-specification.md), [system-design](templates/system-design.md), [evaluation-plan](templates/evaluation-plan.md), [production-checklist](templates/production-checklist.md).

Worked examples (read one when calibrating depth and tone): [single agent](examples/single-agent-system.md), [multi-agent](examples/multi-agent-system.md), [advanced RAG](examples/advanced-rag-system.md), [GraphRAG](examples/graphrag-system.md), [agentic RAG](examples/agentic-rag-system.md).

## Response contract for design and review answers

1. **Requirements** - confirmed vs assumed.
2. **Recommendation** - the architecture in one paragraph plus a diagram when useful.
3. **Decisions** - decision records for major choices, including what was *rejected* and why.
4. **Bounds, failure, security** - limits, failure behavior, trust boundaries.
5. **Evaluation** - how quality, latency, and cost will be measured.
6. **Risks and open questions** - what would change the design (e.g., "if the corpus grows past N, add a reranker").
7. **Next steps** - first milestone and its acceptance test.

Never claim zero bugs, guaranteed accuracy, or production readiness without evidence.
