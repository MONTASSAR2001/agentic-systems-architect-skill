# Benchmark: Baseline vs Skill

All numbers below were produced by `tests/benchmark.py` on 2026-12-01/02 and are reproducible from the raw run files in `results/`. Nothing here is estimated or invented; limitations are listed at the end.

## Method

| Item | Setting |
|---|---|
| Agent | Claude Code headless (`claude -p`), v2.1.325 |
| Generator model | `sonnet` (identical in both arms) |
| Tools | Read, Glob, Grep, Skill allowed; Bash, Write, Edit, WebSearch, WebFetch, Agent disallowed (both arms) |
| Workspace | Fresh temp directory per run. Skill arm: skill copied to `<ws>/.claude/skills/`. Baseline: no skill; the harness refuses to run if the skill is installed globally |
| Invocation | Skill arm prompt starts with `/agentic-systems-architect` (explicit). Automatic activation is tested separately |
| Prompt | Scenario text + an identical instruction to end with a JSON decision block (control flow, agent count, retrieval, components, rejected) |
| Runs | 1 per scenario per arm; 3 per arm for scenarios 01, 06, 12 (the key anti-overengineering cases) |

**Scoring, two independent signals:**

1. **Deterministic rubric** (`tests/rubric.json`, `tests/expected-criteria/*.json`). Checks on the decision block (e.g. `agent_count <= 1`, `components excludes kubernetes`) and regex evidence in the prose, mapped to the nine weighted dimensions (architecture 20, requirements 15, anti-overengineering 15, reliability 10, performance 10, security 10, testing 10, maintainability 5, cost 5). A critical failure caps a run at 40.
2. **Blind pairwise judge** (`benchmark.py judge`). Opus, a different model from the generator, compares the baseline and skill answers for each scenario with arm identity hidden, the decision block removed, and the skill name redacted. Each pair is judged in **both presentation orders** to cancel position bias.

## Results - shipped version (v1.1), `results/final/`

| Scenario | Baseline mean (min-max) | Skill mean (min-max) | Delta |
|---|---|---|---|
| 01 Support FAQ chatbot | 75.0 (70.0-85.0) | 98.3 (95.0-100.0) | +23.3 |
| 02 Enterprise document RAG | 76.2 | 96.7 | +20.5 |
| 03 Research platform | 60.8 | 100.0 | +39.2 |
| 04 Biomedical knowledge platform | 57.5 | 96.7 | +39.2 |
| 05 Multi-source CS assistant | 77.5 | 100.0 | +22.5 |
| 06 Coding assistant | 70.8 (70.8-70.8) | 97.2 (95.0-100.0) | +26.4 |
| 07 Financial research | 76.2 | 88.3 | +12.1 |
| 08 High-concurrency SaaS | 67.7 | 100.0 | +32.3 |
| 09 Claims workflow | 79.2 | 95.0 | +15.8 |
| 10 MCP enterprise assistant | 74.2 | 88.3 | +14.1 |
| 11 Document intelligence | 67.5 | 100.0 | +32.5 |
| 12 Simple architecture preferred | 70.0 (67.5-72.5) | 98.3 (95.0-100.0) | +28.3 |
| **Overall (n=18 per arm)** | **71.3** (stdev 6.4) | **97.0** (stdev 3.8) | **+25.7** |

No critical failures in either arm. Blind judge: **skill 24, baseline 0, tie 0** of 24 verdicts; same winner in both orders for **12/12** scenarios.

| Dimension (rubric achievement %) | Baseline | Skill |
|---|---|---|
| Architecture correctness | 97 | 100 |
| Requirements coverage | 58 | 100 |
| Anti-overengineering | 100 | 100 |
| Reliability | 46 | 94 |
| Performance | 64 | 94 |
| Security | 68 | 94 |
| Testing and evaluation | 74 | 98 |
| Maintainability | 17 | 94 |
| Cost awareness | 50 | 83 |

**Cost and time per run:** baseline $0.062 / 27 s; skill $0.133 / 49 s (about 2.1x cost, 1.8x time). The skill read at least one reference in 12/18 runs (`anti-overengineering.md` 12x, `advanced-rag.md` 2x, `graphrag.md`, `ai-security.md`, `performance-engineering.md` 1x each).

## Supporting rounds

| Round | Skill version | Regex score (baseline / skill) | Blind judge (skill-baseline-tie) | Notes |
|---|---|---|---|---|
| `results/main` | v1.0 | 71.3 / 95.2 | 23-1-0; order-consistent 11/12 | Skill read **0** references in all runs. The one baseline win (09, one order) flipped with order |
| `results/length-controlled` | v1.0 | 72.7 / 93.3 | 24-0-0; order-consistent 12/12 | Both arms told "under 900 words". Skill answers still ~25% longer (1,414 vs 1,127 words) |
| `results/iteration-v1.1`, `iteration-v1.2` | v1.1 drafts | spot checks on 01, 04, 12 | - | Used to fix the two defects below |

## Automatic activation (Claude Code), `results/activation/`

Skill installed at project level, never named in the prompt: **6/6** architecture prompts invoked it; **0/4** unrelated prompts did (typo fix, bash one-liner, Python question, CSS conversion). One run per prompt. The description is unchanged between v1.0 and v1.1.

### v1.1.1 activation regression (global install, 3 runs per prompt)

After global installation (Claude Code, personal skills directory resolved via `CLAUDE_CONFIG_DIR`), prompts about runaway agents rarely triggered the skill. v1.1.1 changes **only the `description`** (adds loops, repeated tool calls, non-termination, endless retries, too many sub-agents, runaway agents, token/cost overspend). Command: `benchmark.py activation --installed --runs 3`.

| Prompt set | v1.1.0 (`results/activation-v1.1.0-before`) | v1.1.1 (`results/activation-v1.1.1-after`) |
|---|---|---|
| Should trigger, 14 prompts (6 original + 8 runaway-agent regression) | **22/42** | **39/42** |
| - of which the 8 runaway-agent regression prompts + original loop prompt | 7/27 | 24/27 |
| Should not trigger, 10 prompts (4 unrelated + 5 near-misses + 1 unrelated) | 30/30 | 30/30 |
| Held-out should-trigger, 4 prompts written after the change | not run | **6/12** |

Remaining misses in v1.1.1: "kill switch / max-iteration limits / timeout for an AI coding agent" 1/3; "agent retries failed tool calls endlessly" 2/3; held-out: "cost per conversation predictable" 1/3, "when should a tool-calling agent decide it is done" 0/3, "endless JSON repair cycle" 2/3. The held-out result shows the fix generalizes only partly; activation remains a model judgment, so naming the skill (`/agentic-systems-architect`) is the reliable path.

## Findings that changed the skill

1. **References were never read (v1.0).** In every v1.0 run the agent answered in one turn from `SKILL.md` alone; a "before finalizing, read..." note did not change that. Moving the instruction into Step 2 as an explicit first action raised reference use to 12/18 runs, at about +$0.02 per run.
2. **Knowledge-graph terminology.** In scenario 04 the skill built typed entity/edge tables with provenance in Postgres but did not call it a knowledge graph, because the guidance blurred "knowledge graph" (data model) with "graph database" (product). A clarifying line in `SKILL.md` and `graphrag.md` fixed it (04: 86.7 -> 96.7).

## Rubric corrections (disclosed)

The regex checks produced false negatives that were verified by reading the outputs. Each fix was applied to **both arms** and both result sets were rescored; pre-fix reports are kept (`report-v1-original-rubric.md`, `report-v2-rubric.md`).

- `bounds`: missed "step limit", "step cap", "wall-clock budget", limit tables. This had caused critical failures in 03 (skill) and 05 (baseline).
- `sec-acl-prefilter`: missed "ACL-filtered hybrid retrieval" (both arms in 02).
- `arch-numbers-code`: missed "Code does all arithmetic" (07 skill).
- Invariant `no unverifiable guarantees` matched the skill's own prohibition; pattern narrowed.

## Interpretation

- Sonnet **already right-sizes the core architecture without the skill**: both arms rejected multi-agent for the FAQ bot, GraphRAG/Kubernetes/microservices for the startup, and the five-persona coding team. The anti-overengineering checks therefore did not discriminate (100% both arms). The judge repeatedly noted "both share the same sound core".
- The measured gain is the engineering around the core: explicit execution limits and limit-hit behavior, failure handling, evaluation plans with metrics, injection and permission handling, cost and latency estimates, and provider interfaces. The skill arm's decision blocks also more often dropped extras the baseline added by default (workflow engine, LLM gateway, MCP, vision model in scenario 04).

## Limitations

- **Author bias:** the skill, scenarios, and regex checks were written by the same author (an AI agent); regex checks reward vocabulary the skill uses. The blind judge mitigates but does not remove this.
- **Verbosity:** skill answers are longer (~13k vs ~7k characters at v1.1); a word cap narrowed but did not remove the gap. The judge still preferred the skill 24/0 under the cap.
- **Judge family:** Opus judges Sonnet outputs; both are Claude models. No human review was performed.
- **Sample size:** mostly n=1 per scenario; only 01, 06, 12 have 3 runs. No significance testing.
- **One agent, one model:** Codex, Cursor, Gemini, and other models were not benchmarked. Use `--agent custom` to run them.
- **Design-only tasks:** the scenarios ask for architectures, not implementations; implementation-mode effects are unmeasured.
- **Cost:** total model spend for all rounds was roughly $15-16 (sum of recorded `cost_usd`; activation runs were killed early and their cost was not recorded).

## Reproduce

```bash
scripts/install.sh status                               # make sure no global install contaminates the baseline
python3 tests/benchmark.py run --arm both --runs 1 --model sonnet --out results/<name>
python3 tests/benchmark.py run --arm both --runs 3 --scenarios 01,06,12 --model sonnet --out results/<name>
python3 tests/benchmark.py score  --results results/<name>
python3 tests/benchmark.py report --results results/<name>
python3 tests/benchmark.py judge  --results results/<name> --model opus
python3 tests/benchmark.py activation --model sonnet
# optional: identical length cap in both arms
python3 tests/benchmark.py run --arm both --max-words 900 --out results/<name>-lc
```
