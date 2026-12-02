# Multi-Agent Orchestration

Read [anti-overengineering.md](anti-overengineering.md) first: multi-agent must pass its gate. This file assumes it did.

## Contents
- When multi-agent is justified
- Topologies
- Contracts and typed messages
- Scheduling, aggregation, conflict resolution
- Budgets, termination, spawn control
- Checkpointing and recovery
- A bounded orchestrator skeleton
- Anti-patterns

## When multi-agent is justified

Valid reasons (name at least one, with evidence):
1. **Parallelizable breadth:** many independent subtasks (research across sources, analysis of many files) where wall-clock time matters.
2. **Context isolation:** subtasks produce large, noisy intermediate context; workers return compressed findings so the lead stays focused.
3. **Permission/trust boundaries:** a component reading untrusted content must not hold privileged tools (also a security pattern).
4. **Heterogeneous capability:** different models, tools, or runtimes per role, measured to matter.

Known costs: substantially higher token use (Anthropic reported ~15x chat tokens for their multi-agent research system, alongside a 90.2% gain over a single agent on their internal research eval - a breadth-heavy task); coordination failures; harder debugging. Poor fits reported by the same source: tasks where agents must share the same context or have many inter-dependencies, and most coding tasks.

## Topologies

| Topology | Shape | Use when | Watch for |
|---|---|---|---|
| **Supervisor-worker** (orchestrator-workers) | Lead decomposes, workers execute, lead synthesizes | Dynamic decomposition, parallel breadth | Lead bottleneck; vague task specs to workers |
| **Static pipeline** | Fixed stages, each possibly an agent | Stages known in advance | This is usually a workflow; check if stages need agency |
| **Parallel fan-out / fan-in (map-reduce)** | Same worker over N items, code aggregates | Homogeneous items | Concurrency caps; partial failures |
| **Hierarchical** | Supervisors of supervisors | Very large tasks with clear sub-domains | Cost and latency explode; depth > 2 rarely justified |
| **Handoff / routing between peers** | Control passes between specialist agents | Conversational domains with distinct tools/permissions | Ping-pong loops; lost context on handoff |
| **Blackboard / shared workspace** | Agents read/write a shared store | Rarely; specialized problem solving | Race conditions, unclear ownership |

Default: supervisor-worker with depth 1, workers that cannot spawn agents, code-level aggregation where possible.

## Contracts and typed messages

Each worker receives a **task spec** and returns a **result envelope** - both typed and validated.

```python
from typing import Literal
from pydantic import BaseModel, Field

class TaskSpec(BaseModel):
    task_id: str                      # deterministic: hash(parent_id, objective) for dedupe
    objective: str                    # one clear goal
    inputs: dict                      # IDs/references, not whole documents
    output_schema: str                # name of the expected result schema
    allowed_tools: list[str]          # least privilege per worker
    max_iterations: int = 5
    max_tokens: int = 20_000
    deadline_s: float = 120
    boundaries: str = ""              # what NOT to do / overlap to avoid

class WorkerResult(BaseModel):
    task_id: str
    status: Literal["ok", "partial", "failed", "limit_reached"]
    findings: list[dict] = Field(default_factory=list)  # each with source/citation
    confidence: Literal["high", "medium", "low"] = "medium"
    tokens_used: int = 0
    error: str | None = None
```

Good task specs state objective, output format, tools, sources to use/avoid, and the boundary with sibling tasks - vague specs cause duplicated and overlapping work.

## Scheduling, aggregation, conflict resolution

- **Dependency-aware execution:** represent subtasks as a DAG; run ready nodes concurrently under a semaphore; a node runs when all inputs are available.
- **Dedupe:** key tasks by a normalized hash of objective + inputs; skip or reuse duplicates.
- **Aggregation:** prefer code (merge, dedupe by source ID, sort by score). Use an LLM synthesizer only for narrative synthesis, with the merged structured findings as input.
- **Conflicts:** when workers disagree, (1) prefer findings with stronger evidence (primary source, recency), (2) surface the conflict explicitly in the output, (3) optionally run one targeted verification task. Never "average" factual claims.
- **Partial failure:** define per workflow whether the result is still useful with k of n workers (e.g., return with `coverage: 7/9 sources`).

## Budgets, termination, spawn control

Enforce in the orchestrator, not in prompts:
- Global budget: tokens, cost, wall-clock deadline, total LLM calls.
- Per-worker budget: iterations, tokens, deadline (derived from remaining global deadline).
- Spawn limits: max workers per decomposition, max total workers per run, max depth (default 1).
- Termination: stop when the objective's completion criteria are met, the budget is exhausted, or a round adds no new findings.
- On limit hit: cancel outstanding workers, synthesize from what exists, mark the result `partial`.

Scale effort to the query: simple lookups need one agent and a handful of tool calls; reserve many workers for broad, complex tasks.

## Checkpointing and recovery

Persist after each completed node: run ID, DAG state, completed results, budget consumed. On crash/restart, resume from the last checkpoint and re-run only incomplete nodes. Worker tools with side effects must be idempotent (idempotency key = task_id + step). See [reliability-engineering.md](reliability-engineering.md) and [memory-and-state.md](memory-and-state.md).

## A bounded orchestrator skeleton (framework-agnostic)

```python
import asyncio, time

class BudgetExceeded(Exception): ...

class Budget:
    def __init__(self, max_tokens: int, deadline_s: float, max_workers: int):
        self.tokens_left = max_tokens
        self.deadline = time.monotonic() + deadline_s
        self.workers_left = max_workers
    def remaining_s(self) -> float:
        return max(0.0, self.deadline - time.monotonic())
    def charge(self, tokens: int):
        self.tokens_left -= tokens
        if self.tokens_left < 0:
            raise BudgetExceeded("token budget")

async def run_workers(specs, run_worker, budget: Budget, concurrency: int = 4):
    specs = list({s.task_id: s for s in specs}.values())          # dedupe
    specs = specs[: budget.workers_left]                            # spawn cap
    budget.workers_left -= len(specs)
    sem = asyncio.Semaphore(concurrency)

    async def one(spec):
        async with sem:
            timeout = min(spec.deadline_s, budget.remaining_s())
            try:
                result = await asyncio.wait_for(run_worker(spec), timeout)
                budget.charge(result.tokens_used)
                return result
            except asyncio.TimeoutError:
                return WorkerResult(task_id=spec.task_id, status="limit_reached", error="timeout")
            except BudgetExceeded as e:
                return WorkerResult(task_id=spec.task_id, status="limit_reached", error=str(e))
            except Exception as e:  # surface, don't crash the run
                return WorkerResult(task_id=spec.task_id, status="failed", error=repr(e))

    return await asyncio.gather(*(one(s) for s in specs))
```

Frameworks (LangGraph, OpenAI Agents SDK, Microsoft Agent Framework, CrewAI Flows, etc.) provide parts of this; verify each one's current limit/timeout/checkpoint APIs in its docs before relying on them. See [framework-selection.md](framework-selection.md).

## Anti-patterns

- Agents as job-title personas with identical tools and data.
- Free-form agent-to-agent chat until "consensus" - unbounded and untestable.
- Workers spawning workers without a depth limit.
- Passing full transcripts between agents instead of compressed, cited findings.
- Shared mutable scratchpad without ownership rules.
- LLM-based aggregation of data that code could merge.
- No per-worker budget; one runaway worker consumes the whole run.
