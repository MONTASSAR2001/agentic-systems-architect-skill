# Contributing

Thank you for helping improve Agentic Systems Architect. This project values evidence over assertion: changes to behavior should come with a measurement, and changes to facts should come with a source.

## Useful contributions

- **Benchmark scenarios** with machine-readable criteria (`tests/scenarios/` + `tests/expected-criteria/`), especially scenarios where a complex design is genuinely required.
- **Activation prompts** for `tests/activation/prompts.json`: realistic prompts that should trigger the skill, and near-misses that should not.
- **Compatibility reports** for platforms not yet verified (Codex, Cursor, VS Code / Copilot, Antigravity IDE, Windows), with the exact steps and tool versions used.
- **Fact corrections** for fast-moving topics (frameworks, MCP, OpenTelemetry, platform paths), with an official source.
- **Benchmark runs** with other agents or models, reported with the commands used and raw output.

## Development setup

```bash
git clone https://github.com/MONTASSAR2001/agentic-systems-architect-skill.git
cd agentic-systems-architect-skill
python3 -m pip install pyyaml        # only dependency of the validator
scripts/validate.sh                  # must pass before and after your change
```

For local testing of the skill itself, `scripts/install.sh install --scope project --project <a test repo>` keeps your global skill directories untouched.

## Guidelines

1. **Keep `SKILL.md` concise.** It is loaded in full whenever the skill activates. Put depth in a reference file and link it from the reference map; the validator requires every file in the skill to be linked from `SKILL.md`.
2. **Do not duplicate guidance across files.** The validator flags repeated paragraphs.
3. **Stay portable.** Use only the Agent Skills frontmatter fields (`name`, `description`, `license`, `compatibility`, `metadata`, `allowed-tools`). Platform-specific behavior belongs in `docs/COMPATIBILITY.md`, not in the skill.
4. **Verify facts.** Do not add APIs, versions, or compatibility claims you have not checked. Update `docs/SOURCES.md` with the URL, the access date, and the decision it supports.
5. **Never weaken a test to make it pass.** If a check is wrong, fix it for every case and explain why in the pull request. If you must raise a budget in `tests/budgets.json`, say why.
6. **Measure behavior changes.** Changes to `SKILL.md`, the description, or references that affect agent behavior should include before/after numbers from `tests/benchmark.py` (activation or scenarios), with the model and number of runs.
7. **Keep test artifacts out of the skill folder.** Expected answers must never be installed with the skill.

## Pull requests

- One topic per pull request.
- Describe what changed, why, and how you verified it (`scripts/validate.sh` output, benchmark numbers, or tool screenshots for compatibility reports).
- Update `CHANGELOG.md` under an "Unreleased" heading.
- Do not commit credentials, local configuration, personal paths, or large generated files.

## Versioning

Semantic versioning applies to the skill's behavior: patch for wording, description, or fact fixes; minor for new guidance or workflow changes; major for changes that alter the skill's contract (modes, response contract, or default limits) in incompatible ways.
