# Agentic Systems Architect

**An Agent Skill that makes AI coding agents design AI systems the way a careful principal engineer would: requirements first, the simplest architecture that works, explicit limits on every loop, and evaluation before any claim of production readiness.**

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Version 1.1.1](https://img.shields.io/badge/version-1.1.1-informational.svg)](CHANGELOG.md)
[![Format: Agent Skills](https://img.shields.io/badge/format-Agent%20Skills-6f42c1.svg)](https://agentskills.io/specification)
[![Local validation: 53/53](https://img.shields.io/badge/local%20validation-53%2F53%20checks-2da44e.svg)](#validation-and-quality)

```bash
git clone https://github.com/MONTASSAR2001/agentic-systems-architect-skill.git
cd agentic-systems-architect-skill && scripts/install.sh install
```

[What it is](#what-is-agentic-systems-architect) · [Why](#why-it-exists) · [Capabilities](#core-capabilities) · [How it works](#how-it-works) · [Install](#installation) · [Usage](#usage-examples) · [Benchmarks](#benchmarks) · [Compatibility](#compatibility) · [Contributing](#contributing)

---

## What is Agentic Systems Architect?

An **Agent Skill** is a folder containing a `SKILL.md` file (YAML frontmatter plus Markdown instructions) and optional supporting files, following the open [Agent Skills specification](https://agentskills.io/specification). Compatible agents such as Claude Code, OpenAI Codex, Cursor, GitHub Copilot, Gemini CLI, and Google Antigravity read the skill's name and description at startup and load the full instructions only when a request calls for them.

This skill gives an agent a working method for **designing, reviewing, implementing, and hardening AI systems**: LLM applications, single agents, multi-agent orchestration, RAG, GraphRAG, agentic RAG, MCP tool integration, memory and state, evaluation, observability, and AI security.

Its distinguishing feature is an **anti-overengineering engine**. Every agent, datastore, framework, or infrastructure component in a design must be justified by a named requirement that a simpler option fails to meet.

**How it differs from a one-off prompt.** A prompt is text you write or paste for a single conversation. A skill is installed once, discovered automatically, versioned in Git, validated by tests, and loaded in layers:

| Layer | What is loaded | When | Approximate size |
|---|---|---|---|
| Metadata | `name` + `description` | Every session, at startup | ~210 tokens |
| Instructions | `SKILL.md` body: rules, 8-step workflow, escalation ladder, default limits, reference map | When the skill activates | ~3,000 tokens |
| References | 15 topic files, 5 templates, 5 worked examples | Only the files the task needs | 1-4k tokens each |

This *progressive disclosure* keeps the knowledge reusable without filling the context window with material the current task does not need.

## Why it exists

Coding agents are capable of producing plausible AI architectures quickly. The recurring failures are not about knowledge; they are about discipline:

- **Decisions without requirements.** Architectures chosen before traffic, data volume, latency, budget, or security constraints are known, with assumptions presented as facts.
- **Unnecessary multi-agent systems.** Persona agents ("planner", "critic", "manager") added to tasks that are sequential and share one context.
- **Overengineered RAG.** Vector databases for corpora that fit in the context window; GraphRAG for flat document Q&A.
- **Unbounded loops and retries.** Agents and retrieval loops without iteration caps, deadlines, or budgets; retries layered on retries.
- **Uncontrolled cost and latency.** No per-request cost estimate, no latency budget, no plan for provider rate limits.
- **Missing evaluation, security, and observability.** No golden dataset, no injection threat model, no tracing of tokens and cost.
- **Undefined failure behavior.** No answer to "what happens when the provider times out, the tool fails, or the agent hits its limit?"

The skill addresses each of these with explicit rules, a decision workflow, and default limits, while still allowing advanced patterns when the requirements justify them.

## Core capabilities

Each capability is backed by a reference file in [`skills/agentic-systems-architect/references/`](skills/agentic-systems-architect/references/).

| Domain | What the skill guides | Reference |
|---|---|---|
| Agentic AI architecture | Workflows vs agents, pattern catalog (chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer, plan-and-execute, handoffs), tool design, HITL, agent lifecycle | `architecture-principles.md`, `agentic-design-patterns.md` |
| Multi-agent orchestration | When multi-agent is justified, topologies, typed task contracts, dependency-aware scheduling, aggregation, spawn limits, checkpointing, a bounded orchestrator skeleton | `multi-agent-orchestration.md` |
| Advanced RAG | Ingestion, chunking, contextual retrieval, embedding selection, BM25 + dense hybrid with RRF, ACL pre-filtering, query transformation, reranking, citation verification, index lifecycle | `advanced-rag.md` |
| GraphRAG and agentic RAG | When a knowledge graph is justified, structured-first construction, entity resolution, validated graph queries; adaptive retrieval loops with grading, evidence ledgers, and explicit stopping rules | `graphrag.md`, `agentic-rag.md` |
| MCP and tool integration | When to use MCP vs in-process tools, server vetting and pinning, per-user authorization, tool-poisoning risks | `agentic-design-patterns.md`, `ai-security.md` |
| Production engineering | Default system shape (modular monolith, one primary database), capacity and cost formulas, readiness gates with required evidence | `architecture-principles.md`, `production-readiness.md` |
| Reliability and failure recovery | Failure taxonomy, deadlines, retry budgets, idempotency keys, circuit breakers, evaluated fallbacks, durable execution options, dead-letter queues, degraded modes | `reliability-engineering.md` |
| Security and permissions | OWASP LLM Top 10 mapping, privilege separation against prompt injection, tool permission design, tenant isolation, secrets, audit trails | `ai-security.md` |
| Evaluation and observability | Test pyramid with fake models, trajectory tests, retrieval and groundedness metrics, calibrated LLM-as-judge, regression gates; trace structure, cost tracking, alerts | `evaluation-and-testing.md`, `observability.md` |
| Performance, cost, latency | Latency budgets, streaming, parallelism, caching layers, model routing, rate limits, measurement protocol | `performance-engineering.md` |
| Framework selection | Weighted comparison method; dated notes on LangGraph, LangChain, OpenAI Agents SDK, Microsoft Agent Framework, AutoGen status, CrewAI, PydanticAI, DSPy, vector and graph stores, with a verify-before-use protocol | `framework-selection.md` |

<p align="center"><em>Figure 3. Architectural domains and the reference file behind each.</em></p>

```mermaid
flowchart LR
  S(["agentic-systems-architect<br/>SKILL.md"])
  S --> A["Agentic AI patterns, memory, state<br/>agentic-design-patterns.md, memory-and-state.md"]
  S --> M["Multi-agent orchestration<br/>multi-agent-orchestration.md"]
  S --> R["RAG, GraphRAG, agentic RAG<br/>advanced-rag.md, graphrag.md, agentic-rag.md"]
  S --> P["MCP and tool integration<br/>agentic-design-patterns.md, ai-security.md"]
  S --> L["Reliability and performance<br/>reliability-engineering.md, performance-engineering.md"]
  S --> X["Security and permissions<br/>ai-security.md"]
  S --> E["Evaluation and observability<br/>evaluation-and-testing.md, observability.md"]
  S --> F["Selection and readiness<br/>framework-selection.md, anti-overengineering.md, production-readiness.md"]
```

## How it works

1. **Discovery.** At session start the agent sees the skill's name and description alongside other installed skills.
2. **Activation.** The agent loads the skill when a request matches the description (designing, reviewing, debugging, or hardening an AI system, including runaway agent loops and token budgets), or when you invoke it explicitly.
3. **Instructions.** `SKILL.md` sets eight non-negotiable rules, picks a mode (design, review, implement, advise), and defines the workflow and default execution limits.
4. **References.** In design and review mode, the skill's first action is to read `anti-overengineering.md` plus the reference for each pattern being considered.
5. **Deliverables.** Answers follow a response contract: requirements (confirmed vs assumed), recommendation, decision records including rejected options, limits and failure behavior, evaluation plan, risks, and next steps.

<p align="center"><em>Figure 1. Skill execution lifecycle.</em></p>

```mermaid
flowchart TD
  A["User request<br/>e.g. design a RAG system"] --> B["Discovery<br/>name + description listed at session start"]
  B --> C{"Activation"}
  C -->|"automatic: request matches description"| D["Load SKILL.md<br/>rules, workflow, escalation ladder, limits"]
  C -->|"manual: slash command"| D
  D --> E["Select references<br/>anti-overengineering.md + 1-2 pattern references"]
  E --> F["Architecture analysis<br/>requirements, ladder, review, plan"]
  F --> G["Deliverables<br/>proposal, decision records, limits, eval plan, next steps"]
```

## Architecture and decision workflow

The skill runs an eight-step workflow. Steps 1-4 happen before any code is written.

| Step | Purpose | Key output |
|---|---|---|
| 1. Requirements discovery | Capture objective, data, users, traffic, latency, budget, security, existing infrastructure; ask only questions that change the design | Requirements labelled *Confirmed* or *Assumed* |
| 2. Architecture selection | Climb the escalation ladder only as far as requirements force it | Chosen and rejected options, one line each |
| 3. Architecture design | Components, contracts, data flow, retrieval, state, security boundaries, failure handling, observability | Proposal + decision records |
| 4. Architecture review | Correctness, deletion test, bounds, failure, security, cost and latency, evaluation | Ranked findings |
| 5. Implementation plan | Milestones that each end in something runnable | Acceptance criteria per milestone |
| 6. Incremental implementation | Inspect before modifying; isolate providers behind interfaces; test after each change | Working code + tests |
| 7. Validation | Measure quality, latency, cost, loop-limit hits | Measured results, not estimates |
| 8. Production readiness | Evidence-based gates | Each gate: verified, not verified, or N/A |

<p align="center"><em>Figure 2. From requirements to a validated design. Gaps found in review or validation loop back.</em></p>

```mermaid
flowchart TD
  R["1. Requirements<br/>confirmed vs assumed"] --> C["Constraints<br/>traffic, latency, budget,<br/>data, security, existing infra"]
  C --> A["2. Alternatives<br/>escalation ladder: control flow,<br/>retrieval, infrastructure"]
  A --> T["Trade-off analysis<br/>escalation gate, deletion test,<br/>cost and latency estimates"]
  T --> S["3. Selected design<br/>decision records incl. rejected options"]
  S --> V["4. Review<br/>bounds, failure, security,<br/>cost, evaluation"]
  V --> P["5-6. Plan and implement<br/>milestones with acceptance tests"]
  P --> M["7-8. Validate<br/>measure, readiness gates with evidence"]
  V -->|"gap found"| A
  M -->|"requirement unmet"| R
```

Default execution limits the skill applies unless requirements say otherwise: 10 iterations for a single agent loop, delegation depth 1 (workers do not spawn agents), at most 5 parallel workers, 3 iterative retrieval rounds with a novelty stop, 2-3 retries with exponential backoff and jitter on idempotent operations only, a timeout on every network call with a propagated deadline, and a per-request token and cost budget. On any limit hit, the agent stops and returns a partial result with an explicit status.

## Design philosophy

> **Start with the simplest architecture that satisfies the requirements. Add complexity only when justified.**

The skill turns this into three concrete ladders. A design moves up a rung only when you can name the requirement the lower rung fails:

- **Control flow:** conventional code → single LLM call with structured output → deterministic workflow → single agent in a bounded loop → multi-agent.
- **Retrieval:** none or whole corpus in context → keyword/BM25 → hybrid dense + sparse with reranking → advanced techniques → agentic RAG → GraphRAG.
- **Infrastructure:** one deployable + one primary database → add a queue or worker → split services → orchestration platforms such as Kubernetes.

Before any component is added, the escalation gate asks four questions: which requirement does it serve, what concretely fails without it, what does it cost (latency, money, operations), and how would we remove it if wrong. The **deletion test** then removes each component mentally; if no requirement breaks, it goes. Rejecting a component is recorded as a decision, together with the trigger that would justify revisiting it.

This is not a bias against advanced patterns. The [multi-agent](skills/agentic-systems-architect/examples/multi-agent-system.md) and [GraphRAG](skills/agentic-systems-architect/examples/graphrag-system.md) worked examples show cases where those patterns pass the gate.

## When to use it

- Designing a new AI system: a RAG assistant, an internal agent, a document-processing pipeline, an AI SaaS feature.
- Reviewing an existing design or asking "is this overkill?".
- Choosing between workflows and agents, single and multi-agent, RAG and GraphRAG, or between frameworks and datastores.
- Debugging agents that loop, repeat tool calls, never terminate, retry endlessly, spawn too many sub-agents, or overspend tokens.
- Hardening a system for production: failure handling, security, evaluation, observability, cost control.
- Integrating MCP servers and designing tool permissions.

## When not to use it

The skill is written for architectural work on AI systems. It adds little to:

- Writing, editing, summarizing, or translating text.
- General knowledge or programming-language questions.
- Coding tasks unrelated to AI systems (CSS, scripts, CI configuration, ordinary bugs).
- Infinite loops, retries, or budgets outside AI agents, such as a stuck `while` loop or a cloud billing alert.

The activation tests include such near-miss prompts; none of them triggered the skill in 30 runs (see [Benchmarks](#benchmarks)). Loading the skill costs context and time, so it is better left out of tasks it does not help.

## Prompt vs skill

| Aspect | One-off prompt | This skill |
|---|---|---|
| Persistence | Exists only in the conversation where it was pasted | Installed once; available in every session |
| Discovery | You must remember to paste it | Agent sees the description and loads it when relevant |
| Context cost | Full text every time | ~210 tokens until activated; references only when needed |
| Depth | Limited by what you are willing to paste | 15 references, 5 templates, 5 worked examples |
| Maintenance | Copies drift between people and documents | One versioned source in Git, with a changelog |
| Quality control | Usually none | Structural validation, regression invariants, benchmark scenarios |
| Model capability | Unchanged | Unchanged. A skill supplies method and checklists; it does not make the model more intelligent |

<p align="center"><em>Figure 4. A prompt is transient text; a skill is a structured, versioned package loaded in layers.</em></p>

```mermaid
flowchart LR
  subgraph P["One-off prompt"]
    direction TB
    P1["Written or pasted each time"] --> P2["Entire text enters context"]
    P2 --> P3["Lost when the session ends"]
    P3 --> P4["No versioning, tests or review"]
  end
  subgraph K["Agent Skill"]
    direction TB
    K1["Installed once, discovered by name and description"] --> K2["SKILL.md loaded only when relevant"]
    K2 --> K3["References loaded on demand"]
    K3 --> K4["Versioned, validated, benchmarked in Git"]
  end
  P ~~~ K
```

## Installation

**Requirements:** `bash` and `git`. Python 3 with PyYAML is needed only for validation and benchmarks.

### Quick start

```bash
git clone https://github.com/MONTASSAR2001/agentic-systems-architect-skill.git
cd agentic-systems-architect-skill
scripts/install.sh install --dry-run   # preview every action, change nothing
scripts/install.sh install             # link into the skill directories of detected tools
scripts/install.sh status              # show what is installed where
```

Clone to a permanent location: the default **link mode** creates symlinks pointing at the cloned `skills/agentic-systems-architect/` folder, so `git pull` updates every installation at once. If you will delete the clone, use `--mode copy`.

### What the installer does

| Target | Directory | Read by |
|---|---|---|
| `claude` | `$CLAUDE_CONFIG_DIR/skills/` (default `~/.claude/skills/`) | Claude Code |
| `agents` | `~/.agents/skills/` | OpenAI Codex, Cursor, Gemini CLI, VS Code / GitHub Copilot |
| `antigravity` | `~/.gemini/config/skills/` | Google Antigravity (app, IDE, CLI) |

By default (`--targets auto`) it installs only into targets whose tool appears to be present. Optional tool-specific targets (`cursor`, `copilot`, `gemini`, `antigravity-legacy`) are installed only when named explicitly. Run `scripts/install.sh targets` to list every path.

**Safety properties** (covered by `tests/test_install.sh`): the installer creates, replaces, or removes an entry only if it is a symlink to this repository's skill or a copy carrying its marker file. Any other entry at a target path is reported as a conflict and left untouched, and other skills in the same directories are never modified.

### Other installation options

```bash
# Choose targets explicitly
scripts/install.sh install --targets claude,agents

# Project-level install (commit the copies with your repository)
scripts/install.sh install --scope project --project /path/to/repo --mode copy

# Remove only what this installer created
scripts/install.sh uninstall
```

Manual installation without the script works too: copy `skills/agentic-systems-architect/` into any skill directory listed in [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md). The folder name must stay `agentic-systems-architect`.

### Invoking the skill

| Agent | Manual invocation |
|---|---|
| Claude Code, Cursor, VS Code / Copilot, Gemini CLI, Antigravity CLI | `/agentic-systems-architect <your request>` |
| OpenAI Codex | `$agentic-systems-architect <your request>` |

Automatic activation depends on the model's judgment. When you need the skill applied, invoking it by name is the reliable path.

## Usage examples

Each example can be pasted as is. Prefix it with the manual invocation if the skill does not activate on its own.

**1. Designing an agentic RAG platform**
```text
Design the architecture for an assistant used by 150 support engineers. It must answer questions
across our product docs (4,000 pages), Jira tickets, runbooks, and a deployments API. Simple
questions must answer in under 5 seconds; investigative questions may take 40 seconds. Every
claim needs a citation, and engineers may only see tickets they have access to.
```

**2. Reviewing an existing AI architecture**
```text
Review this design and tell me what is unnecessary: a supervisor agent with six worker agents,
Pinecone, Neo4j, Kafka, and Kubernetes, for a chatbot that answers HR policy questions for 300
employees from 120 PDF policies. Rank findings by severity and give a simpler alternative.
```

**3. Designing a multi-agent workflow**
```text
We review about 40 vendors per month. Each uploads 20-200 security documents, and analysts assess
120 controls across 12 domains. Design an automated first pass that drafts a cited risk memo within
an hour for analyst approval. Vendor documents are untrusted. Justify whether multiple agents are needed.
```

**4. Choosing between RAG and GraphRAG**
```text
Our lawyers want to ask questions like "which suppliers share subcontractors with Acme?" over
12,000 contracts. We also have a procurement database with supplier IDs. Should we use hybrid RAG,
a knowledge graph, or GraphRAG? Explain what would change the decision.
```

**5. Designing MCP integrations**
```text
Design an internal assistant for 3,000 employees that acts across Jira, GitHub, Google Drive,
Salesforce, and PagerDuty through MCP servers, about 140 tools in total. Users must only be able to
do what they could do themselves, and every action needs an audit trail. Some servers are
community-built.
```

**6. Production reliability and cost optimization**
```text
Our research agent sometimes makes 60 model calls for one question, and last week a run looped
overnight and spent $2,000. p95 latency is 40 seconds. Propose limits, retry and timeout policies,
cost budgets, and the monitoring we need, with an estimate of cost per request after the changes.
```

Worked examples with complete reasoning are in [`skills/agentic-systems-architect/examples/`](skills/agentic-systems-architect/examples/).

## Benchmarks

The skill was evaluated against the same agent without it. The results are encouraging but come from a small, author-designed benchmark; read the caveats before relying on them.

<p align="center">
  <img src="docs/assets/fig5-benchmark-results.svg" alt="Benchmark summary: rule-based score 71.3 without the skill versus 97.0 with it; blind judge 24 of 24 verdicts for the skill; cost per run $0.062 versus $0.133; time 27 versus 49 seconds; activation 22 of 42 before and 39 of 42 after v1.1.1, 0 of 30 false triggers, held-out 6 of 12." width="640">
  <br><em>Figure 5. Benchmark summary. Full-scale axes; values from <code>results/</code>.</em>
</p>

### Method

| Item | Setting |
|---|---|
| Task | 12 architecture-design scenarios, from a FAQ chatbot to multi-agent research, GraphRAG, agentic RAG, MCP orchestration, durable workflows, and document intelligence ([`tests/scenarios/`](tests/scenarios/)) |
| Agent | Claude Code headless (`claude -p`), identical tools and prompt in both arms |
| Generator model | Claude Sonnet, both arms |
| Runs | 18 per arm: one per scenario, three for the key anti-overengineering scenarios (01, 06, 12) |
| Signal 1: rule-based score | Deterministic checks on a JSON decision block and on the prose, weighted across nine dimensions; critical failures cap a run at 40 |
| Signal 2: blind judge | Claude Opus compares both answers per scenario with arm identity, skill name, and decision block removed; each pair judged in both presentation orders |

### Results (shipped skill body, `results/final/`)

| Measure | Without skill | With skill |
|---|---|---|
| Rule-based score, mean of 18 runs (0-100) | **71.3** (range 57.5-85.0) | **97.0** (range 88.3-100) |
| Critical failures | 0 | 0 |
| Blind judge verdicts (24) | 0 | **24** (same winner in both orders for 12/12 scenarios) |
| Mean cost per run | $0.062 | $0.133 |
| Mean time per run | 27 s | 49 s |

Two earlier rounds on v1.0 point the same way: 71.3 vs 95.2 with the judge preferring the skill in 23 of 24 verdicts, and 72.7 vs 93.3 (24 of 24) when both arms were capped at 900 words to limit verbosity effects.

**Automatic activation** (Claude Code, installed skill, 3 fresh sessions per prompt):

| Prompt set | v1.1.0 | v1.1.1 |
|---|---|---|
| Should trigger (14 prompts × 3) | 22/42 | **39/42** |
| Should not trigger, incl. 5 near-misses (10 prompts × 3) | 0 false triggers in 30 | **0 false triggers in 30** |
| Held-out prompts written after the v1.1.1 change (4 × 3) | not run | **6/12** |

v1.1.1 changed only the skill's description; the instructions that produced the architecture results are identical in v1.1.0 and v1.1.1.

### What the results show, and what they do not

- **Where the gain comes from.** Without the skill, Sonnet already chose right-sized core architectures, so the anti-overengineering checks did not separate the arms (100% for both). The judge's stated reasons point to what the skill adds around the core: explicit execution limits, failure behavior, evaluation plans with metrics, security and permission handling, and cost and latency estimates.
- **Cost.** The skill roughly doubles cost and adds about 80% to response time per design task.
- **Author bias.** The skill, the scenarios, and the rule-based checks were written by the same author; the checks reward vocabulary the skill uses. The blind judge reduces but does not remove this.
- **Verbosity.** Answers with the skill are longer; the length-capped round narrows this concern without eliminating it.
- **Limited coverage.** One generator model (Sonnet), one judge family (Claude), mostly one run per scenario, no human review, no significance testing, design tasks only.
- **Activation.** Held-out activation was 6/12: the description change generalizes only partly to new phrasings.

These are indicative results for one model and one benchmark, not a guarantee of improvement in your environment. Full methodology, rubric corrections, and raw data: [docs/BENCHMARK.md](docs/BENCHMARK.md) and [`results/`](results/).

## Project structure

```
agentic-systems-architect-skill/
├── skills/agentic-systems-architect/   # the portable skill: the only folder that gets installed
│   ├── SKILL.md                        # rules, workflow, escalation ladder, limits, reference map
│   ├── references/                     # 15 focused references, loaded on demand
│   ├── templates/                      # architecture proposal, agent spec, system design, eval plan, checklist
│   └── examples/                       # 5 worked examples
├── scripts/
│   ├── install.sh                      # install / status / uninstall / targets
│   └── validate.sh                     # one-command offline validation
├── tests/
│   ├── validate-skill.py               # spec, structure, budgets, regression invariants
│   ├── invariants.json, budgets.json   # required concepts, forbidden guidance, context budgets
│   ├── test_install.sh                 # installer tests in a sandboxed HOME
│   ├── test_scorer.py                  # benchmark scorer self-test
│   ├── benchmark.py                    # baseline-vs-skill runner, scorer, report, judge, activation
│   ├── scenarios/, expected-criteria/  # 12 scenarios and their machine-readable expectations
│   ├── rubric.json                     # weighted scoring rubric
│   └── activation/prompts.json         # should / should-not trigger prompts
├── results/                            # raw benchmark runs, scores, reports, judge verdicts
└── docs/
    ├── BENCHMARK.md, AUDIT.md          # methodology, results, audit of verified and unverified items
    ├── COMPATIBILITY.md, SOURCES.md    # platform paths and dated source register
    └── assets/                         # figure sources (Mermaid) and the benchmark chart (SVG)
```

Tests and expected benchmark answers live outside the skill folder, so they are never installed and cannot leak into an agent's context.

<p align="center"><em>Figure 6. Repository architecture: what is installed, what validates it, and what produces the evidence.</em></p>

```mermaid
flowchart TB
  subgraph SK["skills/agentic-systems-architect - installed"]
    S["SKILL.md<br/>rules, workflow, reference map"] --> RF["references/ - 15 files"]
    S --> TP["templates/ - 5 files"]
    S --> EX["examples/ - 5 files"]
  end
  subgraph SC["scripts/ - not installed"]
    I["install.sh<br/>install, status, uninstall"]
    V["validate.sh"]
  end
  subgraph TS["tests/ - not installed"]
    VS["validate-skill.py<br/>invariants.json, budgets.json"]
    TI["test_install.sh"]
    BM["benchmark.py<br/>scenarios/, expected-criteria/,<br/>rubric.json, activation/"]
  end
  I -->|"symlink or copy"| PD[("Agent skill directories")]
  PD -.-> SK
  V --> VS
  V --> TI
  VS -.->|"checks"| SK
  BM -->|"writes"| RS["results/"]
  RS --> DC["docs/<br/>BENCHMARK.md, AUDIT.md,<br/>COMPATIBILITY.md, SOURCES.md"]
```

## Validation and quality

```bash
scripts/validate.sh
```

Offline, no model calls. Results for v1.1.1:

| Check | Result |
|---|---|
| Spec, structure, budgets, regression invariants (`tests/validate-skill.py`) | 53/53 passed |
| Installer tests in a sandboxed HOME (`tests/test_install.sh`) | 23/23 passed |
| Benchmark scorer self-test (`tests/test_scorer.py`) | 6/6 passed |
| Claude Code `claude plugin validate` (run when `claude` is installed) | passed |
| `shellcheck`, `skills-ref validate` | not run (tools not installed); `validate.sh` runs them when available |

The validator enforces, among other things: Agent Skills naming and length rules, that every file is linked from `SKILL.md`, no broken links, no duplicated paragraphs, context budgets (`SKILL.md` at most 250 lines and about 4,500 tokens), required concepts (bounded loops, least privilege, API verification), and forbidden guidance (unbounded loops, deprecated APIs, unverifiable guarantees, hardcoded secrets).

Benchmarks use the `claude` CLI and incur model costs:

```bash
scripts/install.sh uninstall --targets claude          # a global install would contaminate the baseline arm
python3 tests/benchmark.py run --arm both --runs 1 --model sonnet --out results/my-run
python3 tests/benchmark.py score  --results results/my-run
python3 tests/benchmark.py report --results results/my-run
python3 tests/benchmark.py judge  --results results/my-run --model opus
python3 tests/benchmark.py activation --model sonnet --runs 3
```

Other CLI agents can be benchmarked with `--agent custom --agent-cmd '<command using {prompt_file}>'`.

## Compatibility

The skill uses only portable frontmatter fields (`name`, `description`, `license`, `metadata`). Platform support differs in what has actually been tested:

| Status | Platforms |
|---|---|
| **Verified directly** | **Claude Code:** project-level and global (`CLAUDE_CONFIG_DIR`) discovery, manual invocation, automatic activation. **Gemini CLI:** `gemini skills list` finds the skill in `~/.agents/skills`, `~/.gemini/skills`, and project `.agents/skills` (trusted folders only). **Antigravity CLI:** loads the skill from project `.agents/skills` and global `~/.gemini/config/skills` (negative control without the skill failed as expected) |
| **Installation path follows official docs, not tested** | OpenAI Codex (`~/.agents/skills`), Cursor (`~/.agents/skills`, `~/.cursor/skills`), VS Code / GitHub Copilot (`~/.agents/skills`, `~/.copilot/skills`, `~/.claude/skills`), Antigravity IDE and app |
| **Not tested** | Windows (the installer needs bash; use WSL or Git Bash, or `--mode copy`), other Agent Skills implementations |

Paths, caveats (duplicate listings, workspace trust, `CLAUDE_CONFIG_DIR`), and how to verify discovery in each tool: [docs/COMPATIBILITY.md](docs/COMPATIBILITY.md).

## Security and trust

A skill is instructions that an AI agent will follow, and an installed skill is loaded into sessions automatically. Treat installing any third-party skill like adding a dependency:

- **Read it before installing.** The installed folder (`skills/agentic-systems-architect/`) contains only Markdown files: instructions and illustrative code snippets, no scripts or binaries. It does not use the experimental `allowed-tools` field to pre-approve tools. The repository's shell and Python files are for installation and testing and are never installed.
- **Inspect the installer** (`scripts/install.sh`) and preview with `--dry-run`. It writes only symlinks or marked copies in skill directories.
- **Pin a version** (`git checkout v1.1.1`) if you want installations to change only when you decide.

No independent security audit has been performed. The skill's own security guidance (prompt injection, tool permissions, MCP server vetting) is in [`ai-security.md`](skills/agentic-systems-architect/references/ai-security.md). To report a vulnerability, see [SECURITY.md](SECURITY.md).

## Contributing

Contributions are welcome, especially new benchmark scenarios, activation prompts (positive and near-miss), verified compatibility reports for untested platforms, and corrections to dated framework facts. See [CONTRIBUTING.md](CONTRIBUTING.md). In short:

1. Keep `SKILL.md` concise; put depth in a reference and link it from the reference map.
2. Re-verify fast-moving facts against official documentation and update [docs/SOURCES.md](docs/SOURCES.md) with the date.
3. Run `scripts/validate.sh`; do not weaken checks to make them pass.
4. For behavior changes, run the relevant benchmark or activation tests and report before/after numbers.

## Roadmap

Proposed, not yet done:

- Human-labelled review of benchmark outputs to calibrate the judge and rule-based checks.
- More runs per scenario and significance testing.
- Benchmarks with other agents and models (Codex, Gemini) and a non-Claude judge.
- Implementation-mode scenarios that modify a real repository and run its tests.
- Scenarios where complex designs are genuinely required at scale, to test for under-engineering.
- Further activation work on held-out phrasings.
- Verified compatibility reports for Codex, Cursor, VS Code / Copilot, and the Antigravity IDE.
- A PowerShell installer for native Windows and a CI workflow running `scripts/validate.sh`.

## License, acknowledgments, and references

Released under the [MIT License](LICENSE).

This skill builds on published engineering guidance and research, including the [Agent Skills specification](https://agentskills.io/specification); Anthropic's [Building effective agents](https://www.anthropic.com/engineering/building-effective-agents), [multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system), and [contextual retrieval](https://www.anthropic.com/news/contextual-retrieval) write-ups; [Microsoft GraphRAG](https://microsoft.github.io/graphrag/); the [OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/); the [Model Context Protocol](https://modelcontextprotocol.io/specification) specification; and research papers including Self-RAG, Corrective RAG, Adaptive-RAG, ReAct, RAGAS, and Reciprocal Rank Fusion. The complete source register, with access dates and the decisions each source supports, is in [docs/SOURCES.md](docs/SOURCES.md). Product and framework names belong to their respective owners; this project is not affiliated with or endorsed by any of them.

To cite this project, see [CITATION.cff](CITATION.cff).
