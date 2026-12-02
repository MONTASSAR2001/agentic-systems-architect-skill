# System Design: [System name]

> Detailed design that follows an accepted architecture proposal. Include only sections relevant to the system.

## 1. Component architecture
Mermaid component diagram; for each component: responsibility, interfaces, owned data, technology, scaling unit.

## 2. Workflows
For each critical workflow: sequence or state diagram, steps, which steps are LLM/agentic vs deterministic, limits.

```mermaid
stateDiagram-v2
  [*] --> received
  received --> retrieving
  retrieving --> generating
  generating --> validating
  validating --> completed
  validating --> generating: repair (max 1)
  retrieving --> failed: timeout
  generating --> failed: provider down after fallback
```

## 3. Agent responsibility matrix (if agents exist)

| Agent | Responsibility | Inputs | Outputs | Tools | Permissions | Limits |
|---|---|---|---|---|---|---|

## 4. Communication contracts
Typed message schemas between components/agents; versioning; error envelope.

## 5. Data flow
Diagram from sources -> ingestion -> stores -> retrieval -> model -> user; mark where sensitive data flows and where it is redacted.

## 6. Data model / schema
Tables/collections/indexes with keys, tenant columns, ACL fields, version fields, retention.

## 7. Retrieval architecture
Parsing, chunking, metadata, embedding model (pinned), indexes (sparse/dense), fusion, filters, rerank, context assembly, citation format, update/deletion flow.

## 8. API contracts
Endpoints, request/response schemas, streaming format, error codes, idempotency keys, auth, rate limits.

## 9. State management
Session/run state, checkpoints, memory records, consistency guarantees.

## 10. Security boundaries
Trust zones, identities per component, tool permission enforcement points, approval flow, secrets, audit log.

## 11. Failure handling
Failure behavior table per critical workflow; timeouts/retries/fallbacks per dependency; degraded modes.

## 12. Observability
Trace/span structure, metrics, dashboards, alerts, log redaction.

## 13. Deployment
Environments, deployables, configuration, migrations, scaling settings, rollback.
