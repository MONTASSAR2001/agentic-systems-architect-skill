# Production Readiness

"Production ready" is a claim that requires evidence. For each gate below, record the evidence (test run, dashboard link, document) or mark it *not verified*. Use [the checklist template](../templates/production-checklist.md) to report.

## Contents
- Readiness gates and required evidence
- Launch strategy
- Post-launch operations
- Reporting rules

## Readiness gates and required evidence

| Gate | Ready when | Evidence |
|---|---|---|
| **Functional** | Acceptance criteria of all milestones pass | CI run with unit, workflow, integration tests green |
| **Quality** | Eval suite meets thresholds; critical cases 100%; unanswerable cases abstain | Eval report tied to prompt/model/index versions |
| **Bounded execution** | Every loop/fan-out/retry has limits; limit-hit tests pass | Tests asserting `limit_reached` paths |
| **Reliability** | Failure behavior table implemented; failure-injection tests pass; fallbacks evaluated | Failure-injection test report |
| **Performance** | p95 latency, TTFT, and throughput meet targets at expected peak with headroom | Load test report (method, environment, numbers) |
| **Cost** | Cost per request and monthly forecast within budget; spend alerts configured | Cost benchmark + alert config |
| **Security** | Threat model done; injection corpus tests pass; permission and cross-tenant tests pass; secrets in a manager; dependency and MCP server review | Security test results, review notes |
| **Privacy/compliance** | Data flows documented; PII handling, retention, deletion implemented and tested; provider terms checked | DPIA/notes, deletion test |
| **Observability** | Traces with tokens/cost per request; dashboards; alerts routed to an owner | Dashboard links, alert test |
| **Operations** | Runbooks for top failure modes; on-call owner; rollback tested | Runbook links, rollback drill |
| **Configuration** | All environment-specific values externalized and validated at startup | Startup validation test |
| **Data and migrations** | Schema migrations versioned, reversible or forward-fixable, tested on a copy; index rebuild procedure | Migration run log |
| **Documentation** | Architecture, decision log, API contracts, eval method, known limitations | Doc links |

## Launch strategy

- Feature flags for new prompts/models/agents; ability to switch back instantly.
- Shadow mode (run new path silently, compare) for risky changes when feasible.
- Canary or percentage rollout with automated comparison of error rate, latency, cost, and online quality signals.
- Human review queue for early production traffic in high-stakes domains.

## Post-launch operations

- Weekly review of failures, limit hits, low-score and negative-feedback traces; convert into golden-set items.
- Re-run evals on provider model updates or deprecations; pin model versions where the provider allows.
- Track cost and quality trends per release.
- Periodic re-validation of security controls (new tools, new data sources, new MCP servers).

## Reporting rules

- Report each gate as: **Verified** (with evidence), **Not verified**, **Failed**, or **N/A** (with reason).
- Never summarize as "production ready" if any required gate is Not verified or Failed; state what remains.
- Distinguish measured numbers from estimates.
