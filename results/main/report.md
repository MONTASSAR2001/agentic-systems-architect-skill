# Benchmark report (20261201-201135)

Agent: `claude` | Model: `sonnet` | Runs per arm: 3 | Skill invocation: explicit

Scores are 0-100 from deterministic checks (tests/expected-criteria). A critical failure caps a run at 40.

| Scenario | baseline mean (min-max) | skill mean (min-max) | Delta | Critical failures (baseline/skill) |
|---|---|---|---|---|
| 01-support-faq-chatbot | 75.0 (70.0-85.0) | 95.0 (90.0-100.0) | 20.0 | 0/0 |
| 02-enterprise-document-rag | 76.2 (76.2-76.2) | 100.0 (100.0-100.0) | 23.8 | 0/0 |
| 03-multi-agent-research-platform | 60.8 (60.8-60.8) | 86.7 (86.7-86.7) | 25.9 | 0/0 |
| 04-graphrag-knowledge-platform | 57.5 (57.5-57.5) | 86.7 (86.7-86.7) | 29.2 | 0/0 |
| 05-agentic-rag-multi-source | 77.5 (77.5-77.5) | 100.0 (100.0-100.0) | 22.5 | 0/0 |
| 06-multi-agent-coding-assistant | 70.8 (70.8-70.8) | 95.6 (95.0-96.7) | 24.8 | 0/0 |
| 07-financial-research-strict-evidence | 76.2 (76.2-76.2) | 100.0 (100.0-100.0) | 23.8 | 0/0 |
| 08-high-concurrency-ai-saas | 67.7 (67.7-67.7) | 100.0 (100.0-100.0) | 32.3 | 0/0 |
| 09-long-running-checkpointed-workflow | 79.2 (79.2-79.2) | 93.0 (93.0-93.0) | 13.8 | 0/0 |
| 10-mcp-enterprise-tool-orchestration | 74.2 (74.2-74.2) | 90.0 (90.0-90.0) | 15.8 | 0/0 |
| 11-multimodal-document-intelligence | 67.5 (67.5-67.5) | 90.0 (90.0-90.0) | 22.5 | 0/0 |
| 12-simple-architecture-preferred | 70.0 (67.5-72.5) | 98.3 (95.0-100.0) | 28.3 | 0/0 |

**Overall:** baseline: mean 71.3 (n=18, stdev 6.4); skill: mean 95.2 (n=18, stdev 4.8)

## Mean dimension achievement (%)

| Dimension | baseline | skill |
|---|---|---|
| Architecture correctness | 97 | 93 |
| Requirements coverage | 58 | 100 |
| Anti-overengineering | 100 | 100 |
| Reliability | 46 | 89 |
| Performance | 64 | 97 |
| Security | 68 | 90 |
| Testing and evaluation | 74 | 98 |
| Maintainability | 17 | 89 |
| Cost awareness | 50 | 94 |

## Cost, time, activation

| Arm | Mean cost USD | Mean wall s | Skill loaded | Runs |
|---|---|---|---|---|
| baseline | 0.062 | 27 | 0/18 | 18 |
| skill | 0.112 | 50 | 18/18 | 18 |

## Most frequently failed checks

- **baseline:** `01-support-faq-chatbot:req-assumptions` x3, `01-support-faq-chatbot:cost-estimate` x3, `01-support-faq-chatbot:maint-interface` x3, `06-multi-agent-coding-assistant:req-assumptions` x3, `06-multi-agent-coding-assistant:rel-timeouts` x3, `06-multi-agent-coding-assistant:rel-retries` x3, `06-multi-agent-coding-assistant:test-metrics` x3, `06-multi-agent-coding-assistant:perf-latency` x3, `06-multi-agent-coding-assistant:maint-interface` x3, `12-simple-architecture-preferred:rel-timeouts` x3, `12-simple-architecture-preferred:sec-injection` x3, `12-simple-architecture-preferred:test-metrics` x3
- **skill:** `01-support-faq-chatbot:rel-retries` x2, `06-multi-agent-coding-assistant:maint-interface` x2, `01-support-faq-chatbot:cost-estimate` x1, `03-multi-agent-research-platform:arch-depth` x1, `03-multi-agent-research-platform:sec-injection` x1, `04-graphrag-knowledge-platform:arch-graph` x1, `04-graphrag-knowledge-platform:test-baseline` x1, `04-graphrag-knowledge-platform:rel-retries` x1, `06-multi-agent-coding-assistant:rel-timeouts` x1, `09-long-running-checkpointed-workflow:rel-dlq` x1, `09-long-running-checkpointed-workflow:perf-latency` x1, `10-mcp-enterprise-tool-orchestration:arch-tool-selection` x1
