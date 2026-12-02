# Memory and State

## Contents
- Kinds of state
- Context engineering (short-term memory)
- Long-term memory
- Persistent workflow state and checkpoints
- Shared vs isolated state in multi-agent systems
- Memory risks

## Kinds of state

| Kind | Lifetime | Store | Example |
|---|---|---|---|
| Working context | One LLM call | Prompt | Retrieved chunks, tool results |
| Conversation history | Session | Primary DB | Messages, tool calls |
| Workflow/run state | Run (minutes to days) | Primary DB / checkpointer | Step, inputs, outputs, budget used, status |
| Long-term memory | Cross-session | Primary DB (+ vectors if semantic recall needed) | User preferences, facts learned, past resolutions |
| Domain data | Permanent | Systems of record | Orders, documents - accessed via tools, not copied into memory |

Keep each in its proper place; do not use "memory" as a back door to copy domain data that should be fetched fresh with permission checks.

## Context engineering

The context window is a budget. Spend it on what the next decision needs.

- **History management:** keep the last N turns verbatim; summarize older turns into a running summary; drop raw tool outputs after their result has been used (keep a reference ID).
- **Tool outputs:** truncate/paginate at the tool; store large outputs externally and pass a handle.
- **Compaction:** when nearing a threshold (e.g., 70-80% of window), summarize with a fixed schema (goal, decisions, open items, key facts with sources).
- **Isolation:** run large, noisy subtasks in a separate context (sub-agent or separate call) and return a compact result.
- **Stable prefix:** keep the system prompt and tool definitions stable and first so provider prompt caching can apply.

## Long-term memory

Design memory as typed records, not a free-text dump:

```python
from datetime import datetime
from typing import Literal
from pydantic import BaseModel

class MemoryRecord(BaseModel):
    id: str
    tenant_id: str
    user_id: str | None
    kind: Literal["preference", "fact", "episode", "procedure"]
    content: str
    source: str              # conversation/run ID that produced it
    confidence: float
    created_at: datetime
    expires_at: datetime | None
    pii: bool = False
```

- **Write policy:** decide what is worth remembering (explicit user statements, confirmed outcomes), not everything. Prefer explicit "remember this" signals or post-run extraction with validation.
- **Read policy:** retrieve by user/tenant scope first, then relevance (keyword/semantic) and recency; cap the number injected.
- **Update/conflict:** new facts supersede old ones on the same key; keep history for audit.
- **Forgetting:** TTLs, user-initiated deletion, and retention policy compliance. Deletion must reach every derived copy (vectors, caches).
- Users should be able to see and delete what is remembered about them where privacy rules require.

## Persistent workflow state and checkpoints

- Model the workflow as explicit states with allowed transitions; persist state transitions atomically with their outputs.
- Checkpoint after each step with side effects or significant cost; store: run ID, step ID, state snapshot (or diff), config versions, budget consumed.
- Resume = load last checkpoint, re-run incomplete steps. Steps with side effects must be idempotent.
- Options: framework checkpointers (e.g., LangGraph's), durable workflow engines, or a Postgres `runs`/`steps` table. Pick the smallest that meets the durability need; see [reliability-engineering.md](reliability-engineering.md).
- Version the state schema; old checkpoints must remain loadable or be migrated.

```sql
CREATE TABLE runs (
  run_id UUID PRIMARY KEY, workflow TEXT NOT NULL, status TEXT NOT NULL,
  input JSONB NOT NULL, config_version TEXT NOT NULL,
  tokens_used INT DEFAULT 0, cost_usd NUMERIC(10,4) DEFAULT 0,
  created_at TIMESTAMPTZ DEFAULT now(), updated_at TIMESTAMPTZ DEFAULT now()
);
CREATE TABLE steps (
  run_id UUID REFERENCES runs, step_id TEXT, attempt INT,
  status TEXT NOT NULL, output JSONB, error TEXT,
  idempotency_key TEXT UNIQUE, finished_at TIMESTAMPTZ,
  PRIMARY KEY (run_id, step_id, attempt)
);
```

## Shared vs isolated state in multi-agent systems

- **Isolated by default:** each worker has its own context; it receives a task spec and returns a typed result.
- **Shared state is owned:** if agents share a store, each key/section has one writer; others read. Writes are versioned (optimistic concurrency) to avoid lost updates.
- Pass references (IDs, URIs) rather than copying large artifacts between agents.
- The orchestrator owns run state and budgets; workers never mutate it directly.

## Memory risks

- **Memory poisoning:** untrusted content (documents, web pages, other users) causing harmful "facts" to be stored. Only store from trusted channels or with validation; keep provenance.
- **Cross-tenant/user leakage:** every memory read filters by tenant and user in the query.
- **PII accumulation:** classify, minimize, encrypt, and expire.
- **Stale memory:** expiry and confidence decay; prefer fresh data from systems of record for facts that change.
