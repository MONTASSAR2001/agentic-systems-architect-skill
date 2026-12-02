# Performance Engineering

Measure first. Never report an improvement without before/after measurements under comparable conditions, or a clearly labeled estimate with its formula.

## Contents
- Latency budget and where time goes
- Techniques ranked by typical leverage
- Caching layers
- Throughput, concurrency, rate limits
- Retrieval and ingestion performance
- Cost per request
- Measurement protocol

## Latency budget

Decompose the end-to-end target (e.g., p95 3s, TTFT 800ms) across the serial path:

```
request -> auth/validation -> [query rewrite LLM] -> embed query -> search -> rerank
        -> LLM TTFT -> token generation -> post-processing/validation -> response
```

LLM calls almost always dominate. Each serial LLM call adds its TTFT plus `output_tokens / tokens_per_second`. Agents multiply this by iterations. Write the budget per step and compare with traces.

## Techniques ranked by typical leverage

1. **Remove LLM calls** from the serial path (rules or small classifiers for routing; skip query rewriting when not needed; merge steps).
2. **Stream** the final generation; users perceive TTFT, not total time.
3. **Parallelize** independent calls (retrieval from several sources, independent checks) with `asyncio.gather` / equivalents, under a concurrency cap.
4. **Smaller/faster models** for easy steps (routing, grading, extraction); cascade to a stronger model only on low confidence - measured with the eval.
5. **Shorter prompts and outputs:** trim instructions, few-shot examples, and retrieved context; constrain output length; output tokens are slow and expensive.
6. **Provider prompt caching** for stable prefixes (system prompt, tool definitions, static documents). Keep the stable part first and byte-identical.
7. **Async I/O and connection pooling** for HTTP clients and databases; reuse clients.
8. **Move work off the request path:** ingestion, summarization, re-embedding, and evaluation run in background workers.

## Caching layers

| Cache | Key | Safe when | Risks |
|---|---|---|---|
| Provider prompt cache | Prompt prefix | Stable prefixes | None functionally; verify hit rate in usage metrics |
| Exact response cache | Hash(normalized input + model + prompt version + user scope) | Deterministic-enough, non-personalized answers | Staleness; invalidate on data/prompt change |
| Semantic cache | Embedding similarity of query | High paraphrase repeat rate, measured; non-personalized | Wrong answers for near-but-different queries; permission leaks |
| Embedding cache | Hash(text + model) | Always | Model version must be in key |
| Retrieval cache | Hash(query + filters + index version) | Hot queries | Invalidate on index update |
| Tool result cache | Tool + args | Read-only tools with TTL | Staleness |

Never share cache entries across tenants or permission scopes - include scope in the key.

## Throughput, concurrency, rate limits

- Provider limits (requests/min, tokens/min) are usually the first ceiling. Estimate tokens/min at peak; request quota increases or spread across deployments/regions as needed.
- Use a client-side limiter (token bucket) and a bounded concurrency semaphore per provider; queue excess and apply backpressure (429 with retry-after to clients, or async job + polling/webhook).
- For bursty or long tasks, accept the request, enqueue, and return a job ID.
- Size worker pools by Little's law: `concurrency = throughput x latency`.

## Retrieval and ingestion performance

- **ANN tuning:** HNSW `ef_search`/`m` (or IVF `nprobe`) trade recall vs latency - measure recall against exact search on a sample before tuning for speed.
- **Filtered search:** check whether filters are applied pre- or post-ANN; post-filtering can return too few results.
- **Embedding throughput:** batch requests, parallelize under rate limits, cache by content hash, skip unchanged documents.
- **Database efficiency:** indexes on metadata filter columns, avoid N+1 lookups for chunk parents, paginate large reads.

## Cost per request

```
cost = sum_calls(in_tokens x in_price + cached_in_tokens x cached_price + out_tokens x out_price)
     + embedding_tokens x embed_price + rerank_units x rerank_price + infra_share
```

Track it per request in traces (see [observability.md](observability.md)). Levers: fewer calls, smaller models on easy paths, shorter context, caching, batch APIs for offline work (where the provider offers discounted batch processing), capping agent iterations.

## Measurement protocol

1. Define the workload: realistic query mix (sampled from logs or the golden set), concurrency levels, duration.
2. Warm up; then measure p50/p95/p99 latency, TTFT, throughput, error rate, tokens and cost per request, per component (from traces).
3. Use a load tool (e.g., k6, Locust, or a scripted async client). Mock or budget-cap LLM providers when testing your own system's limits; test real providers separately to learn their limits.
4. Change one thing at a time; repeat runs (LLM latency is noisy) and report variance.
5. Report: environment, dataset, configuration, numbers, and what was *not* measured.
