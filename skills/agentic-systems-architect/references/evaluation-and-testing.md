# Evaluation and Testing

Evaluation is a core engineering requirement, designed before implementation. Prefer deterministic checks; use LLM-as-judge only where needed and only after calibrating it against human labels.

## Contents
- The test pyramid for AI systems
- Deterministic tests (unit, tool, workflow)
- Agent behavior and trajectory tests
- RAG and GraphRAG evaluation
- Golden datasets
- LLM-as-judge done properly
- Hallucination and groundedness checks
- Regression gates
- Load, stress, failure injection, cost and latency benchmarks
- Tooling

## The test pyramid

| Layer | What | LLM calls | Runs |
|---|---|---|---|
| Unit | Parsers, chunkers, validators, prompt builders, tool wrappers, budget logic | None (fakes) | Every commit |
| Workflow | State transitions, routing, limits, error paths with a scripted fake model | None | Every commit |
| Integration | Real stores, real tools in a sandbox, recorded or live model | Few | Every PR / nightly |
| Eval suite | Golden set scored by metrics | Many | PRs touching prompts/models/retrieval; nightly |
| End-to-end | Through the API/UI | Some | Pre-release |
| Load / chaos | Throughput, failure injection | Mocked or capped | Pre-release, periodically |

## Deterministic tests

- **Fake model:** an adapter implementing your LLM interface that returns scripted responses (including malformed JSON, tool calls, refusals) so workflow logic is tested without network or variance.
- **Limits are tested:** a fake model that always asks for another tool call must hit `max_iterations` and return `limit_reached`; a slow fake must trigger the timeout path.
- **Tool tests:** argument validation, permission checks, idempotency (same key twice -> one side effect), error mapping.
- **Contract tests:** every LLM step's output schema validates on recorded real outputs.

```python
async def test_agent_stops_at_iteration_cap():
    model = FakeModel(always=ToolCall("search", {"q": "x"}))
    result = await run_agent("question", model=model, limits=Limits(max_iterations=5))
    assert result.status == "limit_reached"
    assert model.calls == 5
```

## Agent behavior and trajectory tests

For realistic prompts, assert on the trajectory, not only the final text: required tool called, forbidden tool not called, argument constraints (e.g., `customer_id` matches the user), number of steps within bounds, approval requested before side effects. Run important cases several times; report pass rate (agents are stochastic).

## RAG and GraphRAG evaluation

**Retrieval (needs labeled relevant chunks/docs per query):**
- Recall@k / hit rate@k - is the evidence retrieved at all?
- MRR / nDCG - is it ranked high?
- Context precision - share of retrieved context that is relevant.
- Context recall - share of required evidence that was retrieved.

**Generation:**
- Faithfulness / groundedness - claims supported by the provided context.
- Answer relevance - addresses the question.
- Correctness vs reference answer (exact match / F1 for short answers; rubric or judge for long).
- Citation accuracy - cited chunks exist and support the claim (check existence in code).
- Abstention quality - correctly says "insufficient evidence" on unanswerable questions (include them in the set).

**GraphRAG additionally:** entity/relation extraction precision and recall, entity-resolution merge precision, gold-path coverage for multi-hop questions, comparison with a hybrid-RAG baseline per question class (see [graphrag.md](graphrag.md)).

Frameworks such as RAGAS (Es et al. 2023, arXiv:2309.15217) define LLM-based variants of these metrics; validate them against human labels on your data before trusting thresholds.

## Golden datasets

- Sources: real user queries (sampled, anonymized), SME-written questions, documents' known Q&A, synthetic questions generated from chunks **and reviewed by a human**.
- Cover: common intents, edge cases, unanswerable questions, adversarial/injection cases, multi-hop, each tenant/permission level.
- Each item: `id, input, reference_answer (optional), relevant_doc_ids, must_include, must_not_include, tags`.
- Start with 30-100 items; grow from production failures (every bug becomes a test). Version the dataset; never tune on the held-out split.

## LLM-as-judge done properly

- Use for subjective qualities (helpfulness, tone, completeness) or when references are long-form.
- Rubric with explicit criteria and a small scale (binary or 1-4), ask for reasoning before the score, judge one criterion per call where possible.
- **Calibrate:** label 50-100 items by humans; measure judge-human agreement; iterate the rubric until acceptable; re-check when changing the judge model.
- Mitigate known biases: position bias (randomize order in pairwise), verbosity bias, self-preference (use a different model family than the generator where feasible).
- Combine with deterministic assertions and periodic human review. Never the only signal.

## Hallucination and groundedness checks

- Structural: every claim cites evidence IDs; IDs exist; quoted spans exist in evidence; numbers/dates appear in evidence.
- Semantic: per-claim entailment (NLI model or judge) against cited evidence.
- Behavioral: unanswerable questions in the golden set; measure false-answer rate.

## Regression gates

- CI runs unit + workflow tests on every change; the eval suite on prompt/model/retrieval/config changes.
- Gate on thresholds with tolerance for noise (e.g., faithfulness must not drop > 2 points; critical-case pass rate must stay 100%).
- Store results per version (prompt, model, index, code SHA) to compare over time.

## Load, stress, failure injection, benchmarks

- Load: target QPS with realistic mix; measure p95/p99, error rate, cost.
- Stress: beyond target to find the breaking point and verify backpressure (no meltdown, clean 429s).
- Failure injection: provider 429/500/timeouts, slow tools, vector store down, malformed model output, worker kill mid-run -> verify the failure behavior table (see [reliability-engineering.md](reliability-engineering.md)).
- Cost and latency benchmarks per request type, tracked per release. Details: [performance-engineering.md](performance-engineering.md).

## Tooling

Options include RAGAS, DeepEval, promptfoo, framework-native evaluators, and observability platforms with dataset/experiment features (e.g., Langfuse, LangSmith, Arize Phoenix). A plain pytest suite plus a JSONL golden set and a scoring script is a valid, portable baseline. Choose by what the team will actually run in CI.
