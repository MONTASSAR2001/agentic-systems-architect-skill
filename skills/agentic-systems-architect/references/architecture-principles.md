# Architecture Principles

## Contents
- Workflows vs agents
- The deterministic-boundary principle
- Contracts and structured outputs
- Default system shape
- Capacity, latency, and cost estimation
- Designing for evolution without speculative infrastructure

## Workflows vs agents

| | Workflow | Agent |
|---|---|---|
| Control flow | Decided by code (fixed or routed paths) | Decided by the model at runtime (loop: think -> act -> observe) |
| Predictability | High; easy to test and audit | Lower; trajectory varies run to run |
| Cost/latency | Known upper bound | Variable; must be bounded explicitly |
| Use when | Steps are known in advance, even if each step uses an LLM | The number/order of steps cannot be known in advance and the task tolerates variance |

Most "agent" requests are workflows. A support bot that classifies intent, retrieves, and answers is a workflow with one or two LLM calls. Choose an agent when the path genuinely depends on intermediate results (open-ended investigation, multi-step tool use where the next tool depends on the last output).

Source framing: Anthropic, "Building effective agents" (Dec 2024) - start with the simplest solution; add agentic complexity only when it demonstrably improves outcomes.

## The deterministic-boundary principle

**The LLM proposes; code disposes.** Put model judgment where judgment is needed and deterministic code everywhere else:

- Validation of model output (schemas, enums, ranges, referential checks) is code.
- Authorization (who may call which tool on which resource) is code, never a prompt instruction.
- Arithmetic, date math, aggregation, joins, sorting, and deduplication are code or SQL, not model reasoning.
- Side effects (payments, emails, writes) go through code that checks preconditions, idempotency keys, and approvals.
- Routing that can be done with rules or a cheap classifier should be.

Each LLM step should have: typed input, typed output, a validator, a bounded retry on validation failure (usually 1), and a defined fallback.

## Contracts and structured outputs

- Define every LLM step's output as a schema (Pydantic, Zod, JSON Schema). Use the provider's native structured-output or tool-call mode when available; validate anyway.
- Version prompts and schemas together; store the version in traces.
- Keep inter-component messages small and typed: IDs and references, not whole documents.
- Error outputs are part of the contract: `{"status": "insufficient_evidence", "missing": [...]}` is a valid, testable result.

```python
from typing import Literal
from pydantic import BaseModel, Field

class Answer(BaseModel):
    status: Literal["answered", "insufficient_evidence", "out_of_scope"]
    answer: str | None = None
    citations: list[str] = Field(default_factory=list)  # chunk IDs, verified by code
    confidence: Literal["high", "medium", "low"]
```

## Default system shape

Unless requirements say otherwise:

- **One deployable** (modular monolith): API layer, domain modules (ingestion, retrieval, orchestration, tools), adapters for LLM providers and stores.
- **One primary database** (frequently Postgres): relational data, vectors (pgvector) at small-to-medium scale, full-text search, job table, workflow checkpoints, audit log.
- **Background worker** only if there is long-running or bursty work (ingestion, batch evaluation, long agent runs). A DB-backed job table is often enough before a broker.
- **Provider abstraction**: a thin internal interface (`complete()`, `embed()`, `rerank()`) so models can be swapped and faked. Not a framework, an interface.
- **Config** via environment + one typed settings object; secrets from a secret manager or env injected at deploy.

Module boundaries inside the monolith are the seams along which you can later split, so keep them clean (no cross-module DB table access, explicit interfaces).

## Capacity, latency, and cost estimation

Write estimates down with formulas so they can be checked.

**Throughput:** `peak_QPS = peak_users x requests_per_user_per_min / 60`. Concurrency in flight `~= peak_QPS x p95_latency_seconds` (Little's law). Compare against provider rate limits (requests/min and tokens/min).

**Latency (serial path):** sum the serial steps: `auth + retrieval (embed query + search + rerank) + LLM TTFT + generation (output_tokens / tokens_per_sec) + post-processing`. Parallel branches cost their max, not their sum. Agents multiply LLM latency by iterations.

**Cost per request:** `sum over LLM calls (input_tokens x in_price + output_tokens x out_price) + embedding + rerank + infra share`. Account for cached-input discounts only when the cache hit rate is measured or explicitly estimated. Multi-agent systems commonly consume several times the tokens of a single agent (Anthropic reported ~4x for agents and ~15x for multi-agent vs chat in their research system) - estimate before committing.

**Monthly:** `cost_per_request x requests_per_month`, plus fixed infra. Compare with the budget; if over, change the architecture (smaller models on easy paths, fewer calls, caching) before optimizing code.

Label every number as *measured* (with method) or *estimated* (with assumptions).

## Designing for evolution without speculative infrastructure

- Build the seam, not the system: an interface for the vector store, not three vector store backends.
- Prefer reversible decisions; spend design time on the irreversible ones (data model, tenancy model, identity, public API contracts).
- Write down the trigger that would justify the next rung ("add a queue when ingestion exceeds N docs/hour or p95 API latency rises above X due to ingestion").
- Do not pre-build for traffic, tenants, or features that are not in the requirements.
