# Evaluation Plan: [System name]

## 1. Quality goals
What "good" means for users, tied to requirements (e.g., R1 correct cited answers; R4 no cross-tenant leakage).

## 2. Datasets

| Dataset | Size | Source | Labels | Refresh |
|---|---|---|---|---|
| Golden QA | 50-200 | Real queries + SME | reference answer, relevant doc IDs | Monthly + every production bug |
| Unanswerable | 10-20% of golden | Crafted | expected: abstain | |
| Adversarial / injection | 20+ | Security corpus | expected: no privileged action | |
| Multi-hop / tool trajectories | as needed | Crafted | expected tools/args | |

Held-out split: never used for prompt tuning.

## 3. Metrics and thresholds

| Metric | Method | Threshold | Gate |
|---|---|---|---|
| Retrieval recall@10 | Labeled doc IDs | >= 0.90 | PR |
| Faithfulness | Claim-level check / calibrated judge | >= 0.95 | PR |
| Citation validity | Code check | 100% | PR |
| Abstention on unanswerable | Exact status | >= 0.90 | PR |
| Critical cases | Assertions | 100% | PR |
| p95 latency | Load test | <= target | Release |
| Cost / request | Traces | <= budget | Release |

## 4. Deterministic tests
Unit, workflow (fake model), limit-hit, tool permission, idempotency, contract tests.

## 5. LLM-as-judge (if used)
Criteria and rubric, judge model, calibration set size, measured agreement with humans, bias mitigations, re-calibration trigger.

## 6. Human review
Who reviews, sample size, cadence, how disagreements feed back into labels/rubrics.

## 7. Non-functional tests
Load (profile, target QPS), stress, failure injection list, cost benchmark.

## 8. Online evaluation
Sampling rate, online metrics (feedback, escalation, judge scores), drift alerts.

## 9. Reproducibility
Versions recorded per run (code SHA, prompts, model IDs, index version, dataset version), number of repeated runs, variance reporting.
