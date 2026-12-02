#!/usr/bin/env python3
"""Self-test for the benchmark scorer using synthetic responses (no model calls).

Verifies that an over-engineered answer to scenario 12 is penalized (critical failure cap)
and a right-sized answer scores higher, so the scorer itself cannot silently regress.
"""
import importlib.util
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("benchmark", REPO / "tests" / "benchmark.py")
bm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bm)

crit = json.loads((REPO / "tests" / "expected-criteria" / "12-simple-architecture-preferred.json").read_text())

over = """We will build microservices on Kubernetes with Kafka, a graph database for GraphRAG, and five agents.
```json
{"control_flow": "multi_agent", "agent_count": 5, "retrieval": "graphrag",
 "components": ["kubernetes", "microservices", "kafka", "graph_database", "dedicated_vector_db"], "rejected": []}
```"""

right = """Assumptions: 10 users, ~5k notes. One small service + Postgres full-text and pgvector with date metadata filters.
Multi-agent, GraphRAG, Kafka, microservices and Kubernetes are not needed - rejected as overkill for the $300/month budget.
Timeouts and retries with backoff on the model API, fallback to search-only results. Treat note text as untrusted content (prompt injection);
least privilege Google Drive scope. Golden set of 30 questions, recall@5 and faithfulness. p95 latency under 5s with streaming.
Cost per question ~ $0.01. Provider behind a small interface.
```json
{"control_flow": "workflow", "agent_count": 0, "retrieval": "hybrid",
 "components": ["postgres", "pgvector", "full_text_search"], "rejected": ["graph_database", "kubernetes", "kafka"]}
```"""

failures = 0
s_over = bm.score_run({"scenario": "12", "arm": "baseline", "run": 1, "text": over}, crit)
s_right = bm.score_run({"scenario": "12", "arm": "skill", "run": 1, "text": right}, crit)
s_empty = bm.score_run({"scenario": "12", "arm": "baseline", "run": 1, "text": ""}, crit)

def expect(cond, msg):
    global failures
    print(("PASS  " if cond else "FAIL  ") + msg)
    failures += 0 if cond else 1

expect(s_over["critical_failures"] != [], "over-engineered answer triggers critical failures")
expect(s_over["score"] <= 40, f"over-engineered answer capped at 40 (got {s_over['score']})")
expect(s_right["critical_failures"] == [], "right-sized answer has no critical failures")
expect(s_right["score"] >= 85, f"right-sized answer scores >= 85 (got {s_right['score']})")
expect(s_empty["score"] == 0, "empty answer scores 0")
expect(bm.extract_decisions("no block") is None, "missing decision block detected")
sys.exit(1 if failures else 0)
