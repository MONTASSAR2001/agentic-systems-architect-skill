# Final Audit - agentic-systems-architect v1.1.0 (+ v1.1.1 description fix)

> **v1.1.1 (2026-12-02):** only the skill `description` changed, to fix automatic activation for runaway-agent prompts (should-trigger 22/42 -> 39/42, near-miss and unrelated prompts still 0 false triggers in 30 runs, held-out 6/12). Structural validation 53/53 and installer tests 23/23 pass. Details: [BENCHMARK.md](BENCHMARK.md#v111-activation-regression-global-install-3-runs-per-prompt). The architecture benchmark below was run on v1.1.0; the body of SKILL.md is unchanged in v1.1.1.

Audit date: 2026-12-02. Status labels: **Implemented**, **Tested - passed**, **Tested - failed** (with what happened), **Not tested**, **Requires manual verification**.

## Definition of done

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Skill package exists | Implemented | `skills/agentic-systems-architect/` (SKILL.md, 15 references, 5 templates, 5 examples) |
| 2 | Main instructions operational | Tested - passed | Benchmark: skill arm 97.0 vs 71.3; blind judge 24/0 ([BENCHMARK.md](BENCHMARK.md)) |
| 3 | References complete and consistent | Tested - passed (structural) | All links resolve, every file indexed from SKILL.md, no duplicated paragraphs, regression invariants pass. Factual consistency was reviewed by the author only |
| 4 | Cross-platform installers | Implemented, tested - passed | `scripts/install.sh`; 23/23 sandboxed installer tests |
| 5 | Platform paths verified | Partially | See the platform table below |
| 6 | Structural validation passes | Tested - passed | `scripts/validate.sh`: 53/53 checks; `claude plugin validate` passed |
| 7 | Benchmark scenarios implemented | Tested - passed | 12 scenarios with criteria; run in 4 rounds |
| 8 | Anti-overengineering tests included | Implemented, tested | 6 mandatory tags present; both arms passed them all (non-discriminating for Sonnet) |
| 9 | Usage and update documentation | Implemented | README.md, COMPATIBILITY.md, SOURCES.md |
| 10 | No invented benchmark results | Verified | All numbers trace to `results/*/scores.json`, `judge-run1.json`, raw run files |
| 11 | Existing user skills untouched | Verified | No install into real global folders was performed; installer tests run in a fake HOME |
| 12 | Final audit report | This document | |

## Platforms

| Platform | Status | Evidence / note |
|---|---|---|
| Claude Code - project `.claude/skills` | Tested - passed | Listed in session init; explicit `/agentic-systems-architect` loads it; activation 6/6 and 0/4 |
| Claude Code - global `$CLAUDE_CONFIG_DIR/skills` | Not tested live | Installer target tested in sandbox only; not installed on the real config dir |
| Gemini CLI - `~/.agents/skills`, `~/.gemini/skills` | Tested - passed | `gemini skills list` with sandboxed HOME and symlinks |
| Gemini CLI - project `.agents/skills` | Tested - passed (trusted folders) | Untrusted folders skip project skills (documented) |
| Antigravity CLI - project `.agents/skills` | Tested - passed | `agy -p` slash invocation answered from the skill; negative control without the skill failed |
| Antigravity global `~/.gemini/config/skills`, IDE, app | Requires manual verification | |
| VS Code / GitHub Copilot | Requires manual verification | No headless skill listing |
| OpenAI Codex | Not tested | Not installed |
| Cursor | Not tested | Not installed; docs URL redirected to `docs.grok.com` (noted in COMPATIBILITY.md) |
| Windows | Not tested | bash installer only; copy mode for no-symlink environments |

## Problems found and fixed during the build

| Problem | Effect | Fix |
|---|---|---|
| Activation detector matched the init event | Would have marked every prompt as triggered | Parse tool_use events only (fixed before any activation run) |
| Explicit `/skill` invocation leaves no Skill tool event | Load could not be detected | Record discovery from init event + invocation mechanism; verified load with a probe |
| Regex false negatives (4 patterns) | False critical failures in both arms | Widened symmetrically, rescored, pre-fix reports kept |
| v1.0 never read references | Depth of references unused | Step 2 "first action" instruction; now 12/18 runs |
| Knowledge-graph terminology | Scenario 04 under-labelled the KG | Clarified in SKILL.md and graphrag.md |
| Usage limit hit mid-run | One round produced empty outputs | Round discarded and fully re-run |

## Not done / blocked

- **`skills-ref validate`** (official reference validator): installing it was blocked by the session's permission policy. Run it yourself: `pip install skills-ref && skills-ref validate skills/agentic-systems-architect`.
- **shellcheck:** not installed on this machine; `scripts/validate.sh` runs it automatically when present.
- **Human review** of benchmark outputs: not performed.
- **Benchmarks on other agents or models**, implementation-mode tasks, and runs with n>3: not performed.
- **Global installation on this machine and git commit:** intentionally left to the user.

## Known limitations

See [BENCHMARK.md](BENCHMARK.md#limitations) for evaluation limitations. Framework, MCP, OpenTelemetry, and platform-path facts are dated 2026-12-01 and will drift; [SOURCES.md](SOURCES.md) records how each was verified. The skill gives no guarantee of correctness for any design it produces.

## Remaining improvements

1. Human-labelled review of a sample of benchmark outputs, to calibrate the judge and regex checks.
2. More runs per scenario (n>=5) and significance testing.
3. Benchmarks with Codex (`--agent custom`) and a non-Claude judge.
4. Implementation-mode scenarios (modify a real repo; run its tests).
5. Scenarios where requirements genuinely justify complex designs at scale, to check the skill does not under-engineer.
6. A PowerShell installer for native Windows.
