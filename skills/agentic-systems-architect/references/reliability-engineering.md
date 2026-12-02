# Reliability Engineering

Every critical workflow must have defined failure behavior: what happens, what the user sees, what is logged, and how it recovers.

## Contents
- Failure taxonomy for LLM systems
- Timeouts and deadlines
- Retries and retry budgets
- Idempotency
- Circuit breakers and fallbacks
- Output validation and repair
- Durable execution, checkpoints, queues
- Cancellation and error propagation
- Graceful degradation
- Failure behavior table (template)

## Failure taxonomy

| Class | Examples | Default handling |
|---|---|---|
| Transient provider | 429, 5xx, connection reset, overloaded | Retry with backoff + jitter, honor `retry-after`; then fallback |
| Slow provider | Hung stream, long TTFT | Timeouts (connect, first token, total); cancel; retry once or fallback |
| Invalid output | Schema violation, missing citations, truncated JSON | Validate; 1 repair attempt with the error message; then fail closed |
| Tool failure | Downstream API error, timeout, permission denied | Return structured error to the agent/workflow; retry only if retryable + idempotent |
| Logic failure | Loop without progress, wrong tool repeatedly | Iteration caps, repeated-action detection, stop with partial result |
| Budget exhaustion | Tokens/cost/time limits | Stop, return partial with status |
| Data failure | Missing/stale index, corrupt document | Detect in ingestion; quarantine; alert |
| Infrastructure | Worker crash, deploy mid-run | Checkpoint + resume; idempotent steps; queue redelivery |

## Timeouts and deadlines

- Set timeouts on **every** network call: connect, read/first-token, and total.
- Propagate an end-to-end **deadline**: each child operation gets `min(own_timeout, remaining_deadline)`.
- Streaming: separate time-to-first-token timeout and an inter-token stall timeout.
- Long-running work belongs in background jobs with their own deadlines, not in an HTTP request.

## Retries and retry budgets

```python
import asyncio, random

RETRYABLE = {408, 409, 429, 500, 502, 503, 504}

async def call_with_retry(fn, *, attempts=3, base=0.5, cap=8.0, deadline):
    for i in range(attempts):
        try:
            return await asyncio.wait_for(fn(), timeout=deadline.remaining())
        except ProviderError as e:                     # your adapter's normalized error
            if e.status not in RETRYABLE or i == attempts - 1 or deadline.remaining() <= 0:
                raise
            delay = e.retry_after or min(cap, base * 2 ** i) * random.uniform(0.5, 1.0)
            await asyncio.sleep(min(delay, deadline.remaining()))
```

- Retry only idempotent operations (or those made idempotent with keys).
- Bound retries per call **and** per request (retry budget, e.g., at most 10% extra calls system-wide) to avoid retry storms.
- Do not stack retries at every layer (SDK + your wrapper + queue = multiplicative). Know which layer retries; disable the others or account for them.

## Idempotency

- Side-effecting tools accept an idempotency key (`run_id:step_id`), stored with the result; a repeat returns the stored result.
- Queue consumers must tolerate redelivery (at-least-once is the common guarantee).
- Use database constraints (unique keys) as the final guard.

## Circuit breakers and fallbacks

- Circuit breaker per dependency: open after N failures in a window, fail fast while open, half-open probe to recover. Prevents piling latency onto a failing provider.
- **Fallback models:** a second provider/model behind the same interface. Run the eval suite against the fallback too - an unevaluated fallback is an untested code path. Prompts may need per-model variants.
- Fallback chain example: primary model -> secondary model -> cached/static answer or "temporarily unavailable" with a ticket/handoff.

## Output validation and repair

Validate structured outputs in code (types, enums, ranges, referential integrity, citations exist). On failure: one repair call including the validation error; then fail closed (return a typed error), never pass invalid data downstream.

## Durable execution, checkpoints, queues

Choose the smallest mechanism that meets the durability requirement:

| Need | Mechanism |
|---|---|
| Request/response under ~30s, no side effects mid-way | None beyond retries/timeouts |
| Multi-step with side effects, minutes long | DB `runs`/`steps` tables with checkpoints and idempotent steps (see [memory-and-state.md](memory-and-state.md)) |
| Long-running, HITL pauses, resumable graphs | Framework checkpointer (e.g., LangGraph persistence) backed by your DB |
| Many long workflows, timers, strong guarantees, cross-service sagas | Durable workflow engine (e.g., Temporal, DBOS, cloud step functions) |

Queues: at-least-once delivery, visibility timeouts longer than the job's max duration (or heartbeats), max delivery attempts, then **dead-letter queue** with the error and payload for inspection and replay. Poison messages must not block the queue. Monitor DLQ depth.

## Cancellation and error propagation

- Cancellation propagates to children (cancel outstanding LLM streams, tool calls, workers) and records `cancelled` status.
- Errors carry: type, retryable flag, component, run/step IDs, user-safe message. Map internal errors to user-facing messages that don't leak internals or prompts.
- Partial failures in fan-out: decide per workflow whether to return partial results (with coverage) or fail.

## Graceful degradation

Define degraded modes in advance, e.g.: reranker down -> serve hybrid results without rerank; vector store down -> keyword search only; primary model down -> fallback model with a notice; everything down -> static help + human handoff. Test each by failure injection.

## Failure behavior table (fill for each critical workflow)

| Failure | Detection | Behavior | User sees | Logged/alerted | Recovery |
|---|---|---|---|---|---|
| Primary LLM 5xx x3 | Retry exhausted | Switch to fallback model | Normal answer (maybe slower) | Warn + metric | Breaker half-open probe |
| Retrieval timeout | Deadline | Answer with `insufficient_evidence` | "I couldn't access the knowledge base" | Error + alert if rate > X% | Automatic |
| Agent hits iteration cap | Counter | Return partial + status | Partial result + what is missing | Metric `limit_reached` | Review traces weekly |
