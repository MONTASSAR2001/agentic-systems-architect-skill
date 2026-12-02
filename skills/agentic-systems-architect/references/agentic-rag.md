# Agentic RAG

Agentic RAG puts retrieval *decisions* (whether, where, what, and when to stop) under model control in a bounded loop. It is a distinct architecture with its own failure modes, not "RAG plus an agent".

## Contents
- When to use it
- Building blocks
- The bounded control loop
- Stopping conditions and thresholds
- Evidence validation and citation verification
- Multi-source and tool-based search
- Cost and latency
- Failure modes

## When to use it

Use when at least one holds (and single-shot hybrid RAG measurably fails):
- **Multiple heterogeneous sources** (docs index, SQL, APIs, web, tickets) and the right source depends on the question.
- **Multi-hop questions** where the second query depends on the first answer.
- **Variable retrieval need:** some queries need no retrieval, some need several rounds.
- **High evidence stakes:** answers must be verified against sources before release.

Do not use when one retrieval round answers most queries, latency budgets are tight (sub-second), or traffic is high and cost-sensitive. A **router + single retrieval** workflow covers many "adaptive" needs at a fraction of the cost.

## Building blocks

| Block | Purpose | Research lineage |
|---|---|---|
| **Adaptive routing** | Decide: no retrieval / single retrieval / iterative, and which source | Adaptive-RAG (Jeong et al. 2024, arXiv:2403.14403) |
| **Retrieval grading** | Judge whether retrieved evidence is relevant/sufficient; trigger correction | Corrective RAG / CRAG (Yan et al. 2024, arXiv:2401.15884) |
| **Self-reflection** | Critique whether the draft is supported by evidence | Self-RAG (Asai et al. 2023, arXiv:2310.11511) |
| **Query planning** | Decompose into sub-questions; order by dependency | Decomposition / IRCoT-style iterative retrieval |
| **Evidence ledger** | Structured store of facts found, with source IDs | Engineering pattern |
| **Verifier** | Check each claim in the final answer against cited evidence | Engineering pattern |

Graders can be small models, cross-encoder scores, or rules (e.g., required entities present) - cheaper and more stable than a large-model judge for every chunk.

## The bounded control loop

```python
from dataclasses import dataclass, field

@dataclass
class Limits:
    max_rounds: int = 3            # retrieval rounds
    max_tool_calls: int = 8
    max_tokens: int = 30_000
    deadline_s: float = 20.0
    min_new_evidence: int = 1      # stop if a round adds fewer new evidence items

@dataclass
class Ledger:
    evidence: dict = field(default_factory=dict)   # evidence_id -> {source, text, score}
    def add(self, items) -> int:
        new = [i for i in items if i["id"] not in self.evidence]
        for i in new:
            self.evidence[i["id"]] = i
        return len(new)

async def answer(question, plan, check_sufficiency, retrieve, grade, synthesize, verify,
                 limits: Limits, clock):
    ledger, calls = Ledger(), 0
    route = await plan(question)                       # {"mode": "none"|"single"|"iterative", "queries": [...]}
    if route["mode"] == "none":
        return await synthesize(question, ledger, allow_no_evidence=True)
    queries = route["queries"]
    for round_no in range(limits.max_rounds):
        if clock.expired() or calls >= limits.max_tool_calls:
            break
        results = []
        for q in queries[: limits.max_tool_calls - calls]:
            results += await retrieve(q)               # source chosen by q["source"]
            calls += 1
        relevant = [r for r in results if await grade(question, r) >= 0.5]
        added = ledger.add(relevant)
        status = await check_sufficiency(question, ledger)  # {"sufficient": bool, "next_queries": [...]}
        if status["sufficient"] or added < limits.min_new_evidence or route["mode"] == "single":
            break
        queries = status["next_queries"]
    draft = await synthesize(question, ledger)
    return await verify(draft, ledger)                 # drops/flags unsupported claims; may return insufficient_evidence
```

Key properties: hard caps on rounds, calls, tokens, and time; an evidence ledger (dedupe by ID); a novelty stop; a verify step before release; explicit `insufficient_evidence` outcome.

## Stopping conditions and thresholds

Stop when **any** holds:
1. Sufficiency check passes (all sub-questions have supporting evidence above threshold).
2. A round adds no new relevant evidence (novelty stop).
3. Any budget (rounds, tool calls, tokens, deadline) is exhausted.
4. The query is classified out of scope.

Calibrate the grader threshold on labeled (question, chunk, relevant?) pairs; record its precision/recall. When stopping on budget without sufficiency, answer with what is supported and state what is missing - or abstain, per the product's policy.

## Evidence validation and citation verification

- Each claim in the answer must reference ledger evidence IDs.
- Code checks: IDs exist; quoted spans exist in the evidence text; numbers in claims appear in evidence (for numeric domains).
- Model check (optional, bounded): per-claim entailment against cited evidence; unsupported claims are removed or flagged.
- For strict domains (finance, legal, medical): no claim without citation; conflicting sources are surfaced, not resolved silently; include as-of dates.

## Multi-source and tool-based search

- Expose each source as a tool with a precise description (what it contains, freshness, when to use).
- Normalize results into a common evidence schema `{id, source, title, text, url, timestamp, score, acl}`.
- Enforce ACLs per source with the end user's identity.
- Web search results are untrusted content: isolate them from privileged tools (see [ai-security.md](ai-security.md)).
- Prefer structured tools (SQL/API) for structured facts; use text retrieval for narrative evidence.

## Cost and latency

Estimate: `rounds x (planner call + retrieval + grading) + synthesis + verification`. A 3-round loop can be 5-10 LLM calls. Mitigations: route simple queries to single-shot RAG; use small models for grading and planning; parallelize independent sub-queries; stream the final synthesis; cache retrieval results within a session.

## Failure modes

| Failure | Mitigation |
|---|---|
| Endless re-querying | Hard round cap + novelty stop |
| Query drift away from the question | Planner always conditions on the original question; log query lineage |
| Over-retrieval floods context | Ledger with top-N per sub-question; compression |
| Lenient grader passes noise | Calibrate on labeled pairs; use rerank scores |
| Confident answer without evidence | Verifier + abstention path + tests for it |
| Injection via retrieved text | Treat evidence as data; no privileged tools in the same context |
