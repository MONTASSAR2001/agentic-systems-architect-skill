# Observability

If you cannot see each LLM call, tool call, retrieval, token count, and cost per request, you cannot debug, optimize, or trust an agentic system.

## Contents
- Trace structure
- What to record
- OpenTelemetry and GenAI conventions
- Logging
- Metrics, dashboards, alerts
- Privacy in telemetry
- Tool options

## Trace structure

One trace per user request or workflow run; nested spans:

```
request (route, user/tenant hash, request_id)
 └─ workflow/agent run (run_id, workflow, config_version, status, limits, budget used)
     ├─ llm.call (model, prompt_version, tokens in/out/cached, cost, latency, TTFT, finish_reason)
     ├─ retrieval (query, filters, top_k, result IDs + scores, latency)
     │   └─ rerank (candidates, kept, latency)
     ├─ tool.call (tool, args redacted, status, latency, retryable error?)
     └─ sub-agent run (task_id, status, tokens, cost)  # child spans recursively
```

Propagate trace context across queues and services so background steps join the same trace.

## What to record

- **Per LLM call:** model and version, prompt template version, input/output/cached token counts, cost, latency, TTFT, finish reason, retries, validation result.
- **Per tool call:** name, redacted arguments, status, latency, error class.
- **Per retrieval:** query (or hash), filters applied (including tenant/ACL), returned IDs and scores, index version.
- **Per run:** iterations, limit hits (`limit_reached` reason), final status, total tokens/cost, user feedback when available.
- **Config versions:** prompt, model, index, code SHA - so regressions can be traced to a change.

## OpenTelemetry and GenAI conventions

OpenTelemetry is the vendor-neutral default for traces/metrics/logs. Its GenAI semantic conventions (`gen_ai.*` attributes; spans for model calls, agent invocation, tool execution) were still marked *Development* (not stable) as of late 2026 and have been reorganized during 2026 - check the current semantic-conventions documentation before standardizing attribute names, and pin the convention version you emit. Many AI observability tools ingest OTel traces, which avoids lock-in.

## Logging

Structured JSON logs with `trace_id`, `run_id`, `tenant_id` (or hash), component, event, level. Log decisions and state transitions, not full prompts by default. Keep full prompt/response capture behind a sampling and redaction policy.

## Metrics, dashboards, alerts

| Metric | Why | Example alert |
|---|---|---|
| p50/p95/p99 latency and TTFT per endpoint/workflow | SLOs | p95 above target for 10 min |
| Error rate by class (provider, tool, validation) | Reliability | > 2% for 5 min |
| Tokens and cost per request; daily spend per tenant | Budget | Spend > 120% of forecast; per-request cost spike |
| Limit hits (iterations, budget, timeout) per workflow | Loops/runaways | Rate doubles vs 7-day baseline |
| Retrieval: empty-result rate, mean top score, abstention rate | Retrieval health | Empty-result rate spike after index update |
| Fallback/circuit-breaker activations | Provider health | Breaker open |
| Online quality: sampled judge scores, user feedback, escalation rate | Quality drift | Score drop beyond tolerance |
| Queue depth, DLQ size, job age | Async health | DLQ > 0 for critical queues |

Dashboards per workflow: volume, latency, cost, errors, limit hits, quality. Review traces of failures and limit hits regularly; feed them into the golden set.

## Privacy in telemetry

Redact PII and secrets before export; hash user identifiers; restrict who can view raw prompts; set retention for traces shorter than or equal to the data's retention policy; consider self-hosted backends when data cannot leave your environment.

## Tool options

Choose by data residency, cost, and existing stack: OpenTelemetry + your existing backend; open-source/self-hostable LLM observability (e.g., Langfuse, Arize Phoenix); framework-native platforms (e.g., LangSmith); provider dashboards (e.g., OpenAI Agents SDK tracing, which sends traces to OpenAI by default). Avoid running two overlapping tracing stacks.
