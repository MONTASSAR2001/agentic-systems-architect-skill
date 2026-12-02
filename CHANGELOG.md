# Changelog

All notable changes to this project are documented here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses [Semantic Versioning](https://semver.org/).

## [1.1.1] - 2026-12-02

### Changed
- Skill `description` now covers runaway-agent problems: agents that loop forever, repeat tool calls, never terminate, retry endlessly, spawn too many sub-agents, run away, or overspend tokens or API cost. No other part of `SKILL.md` changed.

### Added
- Activation regression tests: 8 runaway-agent prompts, 4 held-out prompts, and 5 near-miss negatives (loops, budgets, retries, recursion, and timeouts outside AI agents) in `tests/activation/prompts.json`.
- `benchmark.py activation --installed` (test the installed skill) and `--runs N` (repeat each prompt).

### Results
- Automatic activation, should-trigger: 22/42 -> 39/42. False triggers: 0 in 30 runs before and after. Held-out: 6/12. See [docs/BENCHMARK.md](docs/BENCHMARK.md).

## [1.1.0] - 2026-12-01

### Changed
- Design and review mode now begin by reading `anti-overengineering.md` and the reference for each pattern under consideration. In v1.0.0 references were never read during benchmark runs; in v1.1.0 they were read in 12 of 18.
- Clarified that a knowledge graph is a data model, separate from the choice of a graph database (`SKILL.md`, `references/graphrag.md`).

### Results
- Architecture benchmark, 12 scenarios, 18 runs per arm: rule-based score 71.3 without the skill vs 97.0 with it; blind judge 24/24 verdicts for the skill.

## [1.0.0] - 2026-12-01

### Added
- Initial skill: `SKILL.md`, 15 references, 5 templates, 5 worked examples.
- Cross-platform installer with global and project scopes, link and copy modes, status, and ownership-safe uninstall.
- Structural validator with regression invariants and context budgets; sandboxed installer tests.
- Benchmark harness with 12 scenarios, machine-readable criteria, weighted rubric, blind pairwise judge, and activation tests.
- Compatibility matrix, dated source register, benchmark report, and audit.

[1.1.1]: https://github.com/MONTASSAR2001/agentic-systems-architect-skill/releases/tag/v1.1.1
