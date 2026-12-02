# Production Checklist: [System name] - [version/date]

Status values: **Verified** (evidence linked) / **Not verified** / **Failed** / **N/A** (reason). Gate definitions: see the production-readiness reference.

| Area | Item | Status | Evidence |
|---|---|---|---|
| Functional | All milestone acceptance tests pass in CI | | |
| Quality | Eval suite meets thresholds (versions recorded) | | |
| Quality | Unanswerable / abstention cases pass | | |
| Bounds | Iteration, tool-call, token, timeout limits enforced and tested | | |
| Bounds | Fan-out and delegation depth capped | | |
| Reliability | Timeouts on all network calls; deadline propagation | | |
| Reliability | Retries only on idempotent ops; retry budget | | |
| Reliability | Fallback model/path evaluated | | |
| Reliability | Failure-injection tests pass | | |
| Reliability | Checkpoint/resume tested (if long-running) | | |
| Reliability | DLQ and replay procedure (if queues) | | |
| Performance | Load test at peak + headroom meets p95/TTFT | | |
| Cost | Cost/request measured; monthly forecast within budget | | |
| Cost | Spend alerts and per-tenant limits configured | | |
| Security | Threat model reviewed | | |
| Security | Injection test corpus passes | | |
| Security | Tool permissions enforced in code; approvals for irreversible actions | | |
| Security | Cross-tenant isolation tests pass | | |
| Security | Secrets in manager; none in prompts/logs | | |
| Security | Dependencies and MCP servers reviewed and pinned | | |
| Privacy | PII handling, retention, deletion tested | | |
| Observability | Traces include tokens, cost, latency per step | | |
| Observability | Dashboards and alerts with owners | | |
| Operations | Runbooks; on-call; rollback tested | | |
| Config | Config externalized and validated at startup | | |
| Data | Migrations tested; index rebuild procedure | | |
| Docs | Architecture, decisions, API, eval method, limitations | | |

**Overall:** Ready only if no required item is Not verified or Failed. Remaining items: ...
