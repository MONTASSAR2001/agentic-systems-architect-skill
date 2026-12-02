# Agent Specification: [agent-name]

> One per agent (or per LLM step in a workflow). If two agents have the same tools, data, and permissions, merge them.

## Responsibility
One sentence. What this agent decides or produces, and what it explicitly does **not** do.

## Justification
Why this is a separate agent (parallel breadth, context isolation, permission boundary, different model/tools). "Modularity" alone is not sufficient.

## Interface

**Input schema**
```json
{ "task_id": "string", "objective": "string", "inputs": {}, "deadline_s": 60 }
```

**Output schema**
```json
{ "task_id": "string", "status": "ok|partial|failed|limit_reached", "result": {}, "citations": [], "confidence": "high|medium|low", "tokens_used": 0 }
```

Validation performed by code on output: ...

## Model
Model (and fallback), temperature/settings, prompt template ID and version. Chosen because: eval result / latency / cost.

## Tools and permissions

| Tool | Operations | Scope / resource limits | Side effects | Approval required |
|---|---|---|---|---|
| search_docs | read | user's ACL only | none | no |
| create_ticket | write | own tenant | external | yes (or policy) |

## Limits
| Limit | Value | On hit |
|---|---|---|
| Max iterations | | return partial, status `limit_reached` |
| Max tool calls | | |
| Token budget | | |
| Timeout | | |
| May spawn agents | No (default) | |

## Stop conditions
Completion criteria (when the task is done), plus the limits above.

## Failure behavior
Provider error, tool error, invalid output, timeout - behavior for each.

## State and memory
What it reads/writes, where, with what ownership. Context management (history trimming, output truncation).

## Security
Untrusted inputs it reads; injection mitigations; data it must never output.

## Evaluation
Test cases (deterministic + golden), trajectory assertions, metrics and thresholds.
