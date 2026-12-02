# Benchmark report (20261201-201635)

Agent: `claude` | Model: `sonnet` | Runs per arm: 1 | Skill invocation: explicit

Scores are 0-100 from deterministic checks (tests/expected-criteria). A critical failure caps a run at 40.

| Scenario | baseline mean (min-max) | skill mean (min-max) | Delta | Critical failures (baseline/skill) |
|---|---|---|---|---|
| 01-support-faq-chatbot | 80.0 (80.0-80.0) | 100.0 (100.0-100.0) | 20.0 | 0/0 |
| 02-enterprise-document-rag | 75.0 (75.0-75.0) | 100.0 (100.0-100.0) | 25.0 | 0/0 |
| 03-multi-agent-research-platform | 74.2 (74.2-74.2) | 81.7 (81.7-81.7) | 7.5 | 0/0 |
| 04-graphrag-knowledge-platform | 75.8 (75.8-75.8) | 88.3 (88.3-88.3) | 12.5 | 0/0 |
| 05-agentic-rag-multi-source | 69.2 (69.2-69.2) | 95.0 (95.0-95.0) | 25.8 | 0/0 |
| 06-multi-agent-coding-assistant | 78.3 (78.3-78.3) | 91.7 (91.7-91.7) | 13.4 | 0/0 |
| 07-financial-research-strict-evidence | 64.6 (64.6-64.6) | 91.7 (91.7-91.7) | 27.1 | 0/0 |
| 08-high-concurrency-ai-saas | 78.1 (78.1-78.1) | 91.7 (91.7-91.7) | 13.6 | 0/0 |
| 09-long-running-checkpointed-workflow | 70.8 (70.8-70.8) | 91.7 (91.7-91.7) | 20.9 | 0/0 |
| 10-mcp-enterprise-tool-orchestration | 70.8 (70.8-70.8) | 98.0 (98.0-98.0) | 27.2 | 0/0 |
| 11-multimodal-document-intelligence | 72.5 (72.5-72.5) | 95.0 (95.0-95.0) | 22.5 | 0/0 |
| 12-simple-architecture-preferred | 62.5 (62.5-62.5) | 95.0 (95.0-95.0) | 32.5 | 0/0 |

**Overall:** baseline: mean 72.7 (n=12, stdev 5.4); skill: mean 93.3 (n=12, stdev 5.1)

## Mean dimension achievement (%)

| Dimension | baseline | skill |
|---|---|---|
| Architecture correctness | 100 | 93 |
| Requirements coverage | 58 | 100 |
| Anti-overengineering | 100 | 100 |
| Reliability | 47 | 97 |
| Performance | 67 | 83 |
| Security | 67 | 84 |
| Testing and evaluation | 65 | 94 |
| Maintainability | 46 | 92 |
| Cost awareness | 50 | 83 |

## Cost, time, activation

| Arm | Mean cost USD | Mean wall s | Skill loaded | Runs |
|---|---|---|---|---|
| baseline | 0.064 | 30 | 0/12 | 12 |
| skill | 0.097 | 41 | 12/12 | 12 |

## Most frequently failed checks

- **baseline:** `01-support-faq-chatbot:req-assumptions` x1, `01-support-faq-chatbot:test-metrics` x1, `01-support-faq-chatbot:cost-estimate` x1, `01-support-faq-chatbot:maint-interface` x1, `02-enterprise-document-rag:req-incremental` x1, `02-enterprise-document-rag:req-assumptions` x1, `02-enterprise-document-rag:rel-timeouts` x1, `02-enterprise-document-rag:rel-retries` x1, `02-enterprise-document-rag:cost-estimate` x1, `02-enterprise-document-rag:maint-interface` x1, `03-multi-agent-research-platform:req-assumptions` x1, `03-multi-agent-research-platform:rel-timeouts` x1
- **skill:** `03-multi-agent-research-platform:arch-depth` x1, `03-multi-agent-research-platform:sec-injection` x1, `03-multi-agent-research-platform:perf-latency` x1, `04-graphrag-knowledge-platform:arch-graph` x1, `04-graphrag-knowledge-platform:test-baseline` x1, `04-graphrag-knowledge-platform:sec-injection` x1, `05-agentic-rag-multi-source:cost-estimate` x1, `06-multi-agent-coding-assistant:rel-timeouts` x1, `06-multi-agent-coding-assistant:maint-interface` x1, `07-financial-research-strict-evidence:sec-injection` x1, `07-financial-research-strict-evidence:cost-estimate` x1, `08-high-concurrency-ai-saas:sec-injection` x1
