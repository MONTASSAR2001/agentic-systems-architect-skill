# Architecture Proposal: [System name]

> Scale this document to the project. For a small project, sections 1-5 and 9 in a page or two are enough. Delete sections that do not apply rather than filling them with boilerplate.

## 1. Summary
One paragraph: what the system does, the recommended architecture, and the single most important trade-off.

## 2. Requirements

| # | Requirement | Type | Status |
|---|---|---|---|
| R1 | e.g., Answer employee HR policy questions with citations | Functional | Confirmed |
| R2 | e.g., p95 latency <= 4s | Non-functional | Assumed |
| R3 | e.g., Users only see documents they have access to | Security | Confirmed |

**Key numbers:** users, peak QPS, corpus size (docs/tokens), update rate, latency targets, availability, budget.
**Open questions:** only those that would change the design.

## 3. Architecture selection

| Option | Verdict | Reason |
|---|---|---|
| Conventional application (no LLM) | Rejected / Chosen | ... |
| Deterministic workflow with LLM steps | | |
| Single agent | | |
| Multi-agent | | |
| Traditional RAG | | |
| Advanced RAG (hybrid, rerank, contextual) | | |
| Agentic RAG | | |
| GraphRAG | | |
| Hybrid retrieval | | |

## 4. Recommended architecture

```mermaid
flowchart LR
  U[User] --> API[API / app]
  API --> WF[Workflow or agent]
  WF --> R[Retrieval]
  R --> DB[(Primary DB)]
  WF --> LLM[LLM provider via adapter]
  WF --> T[Tools]
```

Component list: name, responsibility, technology, why it exists (requirement IDs).

## 5. Decision records

### D1: [Decision title]
- **Requirement addressed:** R#
- **Decision:** ...
- **Alternatives considered:** A (rejected because ...), B (rejected because ...)
- **Why preferable:** ...
- **Complexity introduced:** ...
- **Performance implications:** ...
- **Operational implications:** ...
- **Cost implications:** ...
- **Revisit when:** measurable trigger

## 6. Bounds, failure handling, security
- Execution limits (iterations, tool calls, tokens, timeouts, fan-out) and limit-hit behavior.
- Failure behavior for critical workflows (table: failure, behavior, user sees, recovery).
- Trust boundaries, untrusted inputs, privileged actions, tenant isolation, secrets, audit.

## 7. Estimates
Latency (serial path sum), tokens and cost per request, monthly cost - each with formula and assumptions, labeled *estimated*.

## 8. Evaluation plan
Golden set, metrics and thresholds, deterministic tests, judge use (if any) and calibration. See the evaluation-plan template.

## 9. Risks, open questions, and milestones
- Risks with mitigations.
- Milestones: M1 thinnest end-to-end slice + eval harness (acceptance: ...), M2 ..., each testable.
