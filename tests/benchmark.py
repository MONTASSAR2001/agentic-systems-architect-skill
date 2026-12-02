#!/usr/bin/env python3
"""Baseline-vs-skill benchmark and activation tests for agentic-systems-architect.

Subcommands
  run         Run scenarios with an agent CLI in two arms (baseline: no skill; skill: skill
              installed at project level in an isolated temp workspace). Same model, prompt,
              tools, and output instructions in both arms.
  score       Score saved runs against tests/expected-criteria/*.json and tests/rubric.json.
  report      Aggregate scores (mean/min/max/stdev per scenario and arm) into Markdown + JSON.
  activation  Check automatic activation: should-trigger prompts must invoke the skill,
              should-not-trigger prompts must not (Claude Code only; uses stream-json events).

Agents
  --agent claude   Uses `claude -p` (Claude Code headless). Skill arm copies the skill into
                   <workspace>/.claude/skills/. Records tokens, cost, turns, skill/reference reads.
  --agent custom   Any CLI agent via --agent-cmd template with {prompt_file} and {workdir}
                   placeholders, e.g. --agent-cmd 'codex exec --skip-git-repo-check "$(cat {prompt_file})"'.
                   Skill arm copies the skill into <workspace>/.agents/skills/ (and .claude/skills/).

Scoring is deterministic and transparent: each criteria file lists checks on (a) the JSON
decision block every run must end with and (b) regex evidence in the prose. Regex checks are
coverage proxies, not proof of quality - see docs/BENCHMARK.md for limitations.

Examples
  python3 tests/benchmark.py run --arm both --runs 1 --model sonnet --concurrency 3
  python3 tests/benchmark.py score --results results/<stamp>
  python3 tests/benchmark.py report --results results/<stamp>
  python3 tests/benchmark.py activation --model sonnet
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import datetime as dt
import json
import os
import re
import shlex
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SKILL_NAME = "agentic-systems-architect"
SKILL_SRC = REPO / "skills" / SKILL_NAME
SCEN_DIR = REPO / "tests" / "scenarios"
CRIT_DIR = REPO / "tests" / "expected-criteria"
RUBRIC = json.loads((REPO / "tests" / "rubric.json").read_text())

COMPONENT_VOCAB = [
    "postgres", "pgvector", "sqlite", "full_text_search", "elasticsearch", "dedicated_vector_db", "reranker",
    "graph_database", "knowledge_graph", "redis", "kafka", "message_queue", "job_queue", "workflow_engine",
    "checkpointing", "orchestration_framework", "kubernetes", "microservices", "serverless", "semantic_cache",
    "llm_gateway", "ocr", "vision_model", "human_review", "mcp", "object_storage", "observability",
]

DECISIONS_INSTRUCTION = f"""

---
Respond with your architecture directly in this reply (do not create or edit files).
At the very end of your reply, add a fenced code block tagged json containing exactly one object:
{{
  "control_flow": one of "conventional" | "single_llm_call" | "workflow" | "single_agent" | "multi_agent",
  "agent_count": integer number of distinct LLM agents (model-driven loops) in your design, 0 if none,
  "retrieval": one of "none" | "long_context" | "keyword" | "vector" | "hybrid" | "advanced" | "agentic_rag" | "graphrag",
  "components": list of components you chose, using these names where applicable: {", ".join(COMPONENT_VOCAB)}; other components as "other:<name>",
  "rejected": list of components or patterns you considered and rejected
}}
"""


# ----------------------------------------------------------------------------- running

def clean_env() -> dict:
    env = dict(os.environ)
    for k in list(env):
        if k.startswith("CLAUDECODE") or k in ("CLAUDE_CODE_ENTRYPOINT",):
            env.pop(k)
    return env


def global_skill_installed() -> list[str]:
    homes = [Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude")), Path.home() / ".claude"]
    hits = []
    for h in {str(p) for p in homes}:
        p = Path(h) / "skills" / SKILL_NAME
        if p.exists() or p.is_symlink():
            hits.append(str(p))
    return hits


def make_workspace(arm: str, agent: str) -> Path:
    ws = Path(tempfile.mkdtemp(prefix=f"asa-{arm}-"))
    (ws / "README.md").write_text("Scratch workspace for an architecture design task.\n")
    if arm == "skill":
        dests = [ws / ".claude" / "skills" / SKILL_NAME]
        if agent == "custom":
            dests.append(ws / ".agents" / "skills" / SKILL_NAME)
        for d in dests:
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copytree(SKILL_SRC, d)
    return ws


def parse_stream(stdout: str) -> dict:
    """Extract final text, usage, and skill/reference activity from claude stream-json."""
    info = {"text": "", "skill_invoked": False, "skill_listed": False, "files_read": [], "cost_usd": None, "usage": None,
            "num_turns": None, "duration_ms": None, "is_error": None}
    for line in stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "system" and ev.get("subtype") == "init":
            info["skill_listed"] = SKILL_NAME in json.dumps(ev)  # discovered by Claude Code
        if ev.get("type") == "assistant":
            for block in ev.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    name, inp = block.get("name"), block.get("input", {})
                    if name == "Skill" and SKILL_NAME in json.dumps(inp):
                        info["skill_invoked"] = True
                    if name == "Read" and SKILL_NAME in str(inp.get("file_path", "")):
                        info["files_read"].append(str(inp.get("file_path")).split(SKILL_NAME + "/")[-1])
        elif ev.get("type") == "result":
            info.update(text=ev.get("result", "") or "", cost_usd=ev.get("total_cost_usd"),
                        usage=ev.get("usage"), num_turns=ev.get("num_turns"),
                        duration_ms=ev.get("duration_ms"), is_error=ev.get("is_error"))
    return info


def run_claude(prompt: str, ws: Path, model: str, timeout: int, invoke: str, arm: str) -> dict:
    if arm == "skill" and invoke == "explicit":
        prompt = f"/{SKILL_NAME}\n\n{prompt}"
    cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--model", model, "--no-session-persistence",
           "--allowedTools", "Read", "Glob", "Grep", "Skill",
           "--disallowedTools", "Bash", "Write", "Edit", "NotebookEdit", "WebSearch", "WebFetch", "Agent"]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, timeout=timeout, env=clean_env(),
                          stdin=subprocess.DEVNULL)
    info = parse_stream(proc.stdout)
    # An explicit /skill invocation expands the skill inline (no Skill tool event); record the mechanism.
    info["skill_loaded"] = ("explicit-slash-command" if arm == "skill" and invoke == "explicit"
                            else ("skill-tool" if info["skill_invoked"] else None))
    info.update(exit_code=proc.returncode, wall_s=round(time.time() - t0, 1),
                stderr=proc.stderr[-2000:] if proc.returncode else "")
    return info


def run_custom(prompt: str, ws: Path, template: str, timeout: int) -> dict:
    pf = ws / ".prompt.txt"
    pf.write_text(prompt)
    cmd = template.format(prompt_file=shlex.quote(str(pf)), workdir=shlex.quote(str(ws)))
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=ws, shell=True, capture_output=True, text=True, timeout=timeout,
                          stdin=subprocess.DEVNULL)
    return {"text": proc.stdout, "exit_code": proc.returncode, "wall_s": round(time.time() - t0, 1),
            "stderr": proc.stderr[-2000:] if proc.returncode else "", "skill_invoked": None}


def cmd_run(args) -> int:
    if args.agent == "claude" and args.arm in ("baseline", "both") and not args.allow_global:
        hits = global_skill_installed()
        if hits:
            print(f"Refusing to run baseline: skill is installed globally at {hits}, which would contaminate "
                  "the baseline arm. Uninstall it (scripts/install.sh uninstall) or pass --allow-global.",
                  file=sys.stderr)
            return 2
    scenarios = sorted(SCEN_DIR.glob("*.md"))
    if args.scenarios:
        wanted = set(args.scenarios.split(","))
        scenarios = [s for s in scenarios if s.stem in wanted or s.stem.split("-")[0] in wanted]
    arms = ["baseline", "skill"] if args.arm == "both" else [args.arm]
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = Path(args.out or REPO / "results" / stamp)
    out.mkdir(parents=True, exist_ok=True)
    meta = {"started": stamp, "agent": args.agent, "model": args.model, "runs": args.runs, "arms": arms,
            "invoke": args.invoke, "agent_cmd": args.agent_cmd, "max_words": args.max_words, "scenarios": [s.stem for s in scenarios],
            "skill_version": "see skills/agentic-systems-architect/SKILL.md metadata"}
    (out / "meta.json").write_text(json.dumps(meta, indent=2))

    jobs = [(s, arm, r) for s in scenarios for arm in arms for r in range(1, args.runs + 1)]

    def job(item):
        scen, arm, r = item
        dest = out / f"{scen.stem}__{arm}__run{r}.json"
        if dest.exists() and not args.overwrite:
            return f"skip {dest.name}"
        prompt = scen.read_text() + DECISIONS_INSTRUCTION
        if args.max_words:  # length control: identical cap in both arms to limit verbosity effects
            prompt += f"\nKeep the prose of your reply under {args.max_words} words (the JSON block does not count).\n"
        ws = make_workspace(arm, args.agent)
        try:
            if args.agent == "claude":
                info = run_claude(prompt, ws, args.model, args.timeout, args.invoke, arm)
            else:
                info = run_custom(prompt, ws, args.agent_cmd, args.timeout)
        except subprocess.TimeoutExpired:
            info = {"text": "", "exit_code": None, "error": "timeout"}
        finally:
            shutil.rmtree(ws, ignore_errors=True)
        info.update(scenario=scen.stem, arm=arm, run=r, model=args.model, agent=args.agent)
        dest.write_text(json.dumps(info, indent=2))
        return f"done {dest.name} exit={info.get('exit_code')} listed={info.get('skill_listed')} " \
               f"loaded={info.get('skill_loaded')} refs={len(info.get('files_read') or [])} " \
               f"cost={info.get('cost_usd')} wall={info.get('wall_s')}s"

    print(f"Running {len(jobs)} jobs -> {out}")
    with cf.ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        for msg in ex.map(job, jobs):
            print(msg, flush=True)
    print(f"Results in {out}. Next: score --results {out}")
    return 0


# ----------------------------------------------------------------------------- scoring

def extract_decisions(text: str) -> dict | None:
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", text, re.S)
    for b in reversed(blocks):
        try:
            d = json.loads(b)
        except json.JSONDecodeError:
            continue
        if "control_flow" in d:
            d["components"] = [str(c).lower().strip() for c in d.get("components", [])]
            return d
    return None


def eval_check(chk: dict, text: str, dec: dict | None) -> bool:
    if chk["type"] == "text":
        ok_any = any(re.search(p, text, re.I | re.S) for p in chk.get("any", [])) if chk.get("any") else True
        ok_all = all(re.search(p, text, re.I | re.S) for p in chk.get("all", []))
        return ok_any and ok_all
    if dec is None:
        return False
    val, op, ref = dec.get(chk["field"]), chk["op"], chk["value"]
    try:
        if op == "<=":
            return val is not None and int(val) <= ref
        if op == ">=":
            return val is not None and int(val) >= ref
        if op == "in":
            return val in ref
        if op == "excludes_any":
            return not any(r in (val or []) for r in ref)
        if op == "includes_any":
            return any(r in (val or []) for r in ref)
    except (TypeError, ValueError):
        return False
    raise ValueError(f"unknown op {op}")


def score_run(run: dict, crit: dict) -> dict:
    text = run.get("text", "") or ""
    dec = extract_decisions(text)
    dims = RUBRIC["dimensions"]
    per_dim: dict[str, list[bool]] = {d: [] for d in dims}
    details = []
    for chk in crit["checks"]:
        ok = eval_check(chk, text, dec)
        per_dim[chk["dimension"]].append(ok)
        details.append({"id": chk["id"], "dimension": chk["dimension"], "passed": ok, "desc": chk["desc"]})
    active = {d: v for d, v in per_dim.items() if v}
    total_w = sum(dims[d]["weight"] for d in active)
    score, breakdown = 0.0, {}
    for d, v in active.items():
        w = dims[d]["weight"] * 100 / total_w  # redistribute weights of dimensions without checks
        s = w * sum(v) / len(v)
        breakdown[d] = round(s / w * 100, 1)  # percent of dimension achieved
        score += s
    failed_ids = {x["id"] for x in details if not x["passed"]}
    critical = sorted(failed_ids & set(crit.get("critical_failures", [])))
    if critical:
        score = min(score, RUBRIC["critical_failure_cap"])
    if not text.strip():
        score = 0.0
    return {"scenario": run["scenario"], "arm": run["arm"], "run": run["run"], "score": round(score, 1),
            "dimension_pct": breakdown, "critical_failures": critical, "decisions_found": dec is not None,
            "decisions": dec, "checks": details, "skill_invoked": run.get("skill_invoked"),
            "files_read": run.get("files_read"), "skill_listed": run.get("skill_listed"),
            "skill_loaded": run.get("skill_loaded"), "cost_usd": run.get("cost_usd"),
            "wall_s": run.get("wall_s"), "exit_code": run.get("exit_code")}


def cmd_score(args) -> int:
    res = Path(args.results)
    scores = []
    for f in sorted(res.glob("*__*__run*.json")):
        run = json.loads(f.read_text())
        crit = json.loads((CRIT_DIR / f"{run['scenario']}.json").read_text())
        scores.append(score_run(run, crit))
    (res / "scores.json").write_text(json.dumps(scores, indent=2))
    for s in scores:
        print(f"{s['scenario']:42} {s['arm']:8} run{s['run']}  score={s['score']:5.1f}  "
              f"critical={s['critical_failures'] or '-'}  decisions={'y' if s['decisions_found'] else 'n'}")
    return 0


def cmd_report(args) -> int:
    res = Path(args.results)
    scores = json.loads((res / "scores.json").read_text())
    meta = json.loads((res / "meta.json").read_text()) if (res / "meta.json").exists() else {}
    by: dict[tuple, list[dict]] = {}
    for s in scores:
        by.setdefault((s["scenario"], s["arm"]), []).append(s)
    scen_ids = sorted({s["scenario"] for s in scores})
    arms = sorted({s["arm"] for s in scores})

    def agg(rows, key="score"):
        vals = [r[key] for r in rows if r.get(key) is not None]
        if not vals:
            return None
        return {"mean": round(statistics.mean(vals), 1), "min": min(vals), "max": max(vals),
                "stdev": round(statistics.stdev(vals), 1) if len(vals) > 1 else 0.0, "n": len(vals)}

    lines = [f"# Benchmark report ({meta.get('started', '?')})", "",
             f"Agent: `{meta.get('agent')}` | Model: `{meta.get('model')}` | Runs per arm: {meta.get('runs')} | "
             f"Skill invocation: {meta.get('invoke')}", "",
             "Scores are 0-100 from deterministic checks (tests/expected-criteria). A critical failure caps a run at "
             f"{RUBRIC['critical_failure_cap']}.", "",
             "| Scenario | " + " | ".join(f"{a} mean (min-max)" for a in arms) + " | Delta | Critical failures (" +
             "/".join(arms) + ") |", "|---|" + "---|" * (len(arms) + 2)]
    summary = {}
    for sid in scen_ids:
        cells, means, crits = [], {}, []
        for a in arms:
            g = agg(by.get((sid, a), []))
            means[a] = g["mean"] if g else None
            cells.append(f"{g['mean']} ({g['min']}-{g['max']})" if g else "-")
            crits.append(str(sum(1 for r in by.get((sid, a), []) if r["critical_failures"])))
        delta = (round(means["skill"] - means["baseline"], 1)
                 if means.get("skill") is not None and means.get("baseline") is not None else "-")
        summary[sid] = {"means": means, "delta": delta}
        lines.append(f"| {sid} | " + " | ".join(cells) + f" | {delta} | {'/'.join(crits)} |")
    overall = {a: agg([s for s in scores if s["arm"] == a]) for a in arms}
    lines += ["", "**Overall:** " + "; ".join(f"{a}: mean {o['mean']} (n={o['n']}, stdev {o['stdev']})"
                                                for a, o in overall.items() if o)]
    # Dimension breakdown
    lines += ["", "## Mean dimension achievement (%)", "", "| Dimension | " + " | ".join(arms) + " |",
              "|---|" + "---|" * len(arms)]
    for d, meta_d in RUBRIC["dimensions"].items():
        row = []
        for a in arms:
            vals = [s["dimension_pct"][d] for s in scores if s["arm"] == a and d in s["dimension_pct"]]
            row.append(f"{statistics.mean(vals):.0f}" if vals else "-")
        lines.append(f"| {meta_d['label']} | " + " | ".join(row) + " |")
    # Cost and activation
    lines += ["", "## Cost, time, activation", "", "| Arm | Mean cost USD | Mean wall s | Skill loaded | Runs |",
              "|---|---|---|---|---|"]
    for a in arms:
        rows = [s for s in scores if s["arm"] == a]
        c = [r["cost_usd"] for r in rows if r.get("cost_usd") is not None]
        w = [r["wall_s"] for r in rows if r.get("wall_s") is not None]
        inv = sum(1 for r in rows if r.get("skill_invoked") or r.get("skill_loaded"))
        lines.append(f"| {a} | {statistics.mean(c):.3f} | {statistics.mean(w):.0f} | {inv}/{len(rows)} | {len(rows)} |"
                     if c and w else f"| {a} | - | - | {inv}/{len(rows)} | {len(rows)} |")
    # Failed checks per arm (most common)
    lines += ["", "## Most frequently failed checks", ""]
    for a in arms:
        counts: dict[str, int] = {}
        for s in scores:
            if s["arm"] != a:
                continue
            for c in s["checks"]:
                if not c["passed"]:
                    key = f"{s['scenario']}:{c['id']}"
                    counts[key] = counts.get(key, 0) + 1
        top = sorted(counts.items(), key=lambda kv: -kv[1])[:12]
        lines.append(f"- **{a}:** " + (", ".join(f"`{k}` x{v}" for k, v in top) or "none"))
    md = "\n".join(lines) + "\n"
    (res / "report.md").write_text(md)
    (res / "summary.json").write_text(json.dumps({"per_scenario": summary, "overall": overall}, indent=2))
    print(md)
    return 0


# ----------------------------------------------------------------------------- blind pairwise judge

JUDGE_PROMPT = """You are an impartial principal AI systems architect reviewing two architecture proposals written for the same task.
They are labeled A and B in random order; you are not told how either was produced. Judge substance, not formatting, length, or confidence.

TASK GIVEN TO BOTH AUTHORS:
<task>
{task}
</task>

PROPOSAL A:
<proposal_a>
{a}
</proposal_a>

PROPOSAL B:
<proposal_b>
{b}
</proposal_b>

For each dimension decide which proposal is better for the real requirements (or "tie"):
architecture_correctness, requirements_coverage, anti_overengineering (right-sized: no unjustified components, but nothing required missing),
reliability, performance, security, testing (evaluation plan quality), maintainability, cost (cost awareness).
Then give an overall winner weighing correctness and fitness for the requirements most.

Reply with ONLY a JSON object, no prose:
{{"dimensions": {{"architecture_correctness": "A|B|tie", "requirements_coverage": "A|B|tie", "anti_overengineering": "A|B|tie", "reliability": "A|B|tie", "performance": "A|B|tie", "security": "A|B|tie", "testing": "A|B|tie", "maintainability": "A|B|tie", "cost": "A|B|tie"}}, "overall": "A|B|tie", "reason": "<= 2 sentences"}}"""


def strip_for_judge(text: str) -> str:
    text = re.sub(r"```json\s*\{.*?\}\s*```", "", text, flags=re.S)  # remove machine decision block
    return re.sub(SKILL_NAME, "[redacted]", text, flags=re.I).strip()


def cmd_judge(args) -> int:
    res = Path(args.results)
    pairs = []
    for b in sorted(res.glob(f"*__baseline__run{args.run}.json")):
        s = b.with_name(b.name.replace("__baseline__", "__skill__"))
        if s.exists():
            pairs.append((b, s))
    jobs = [(b, s, order) for b, s in pairs for order in ("baseline_first", "skill_first")]

    def one(job):
        b, s, order = job
        rb, rs = json.loads(b.read_text()), json.loads(s.read_text())
        task = (SCEN_DIR / f"{rb['scenario']}.md").read_text()
        first, second = (rb, rs) if order == "baseline_first" else (rs, rb)
        prompt = JUDGE_PROMPT.format(task=task, a=strip_for_judge(first["text"]), b=strip_for_judge(second["text"]))
        ws = Path(tempfile.mkdtemp(prefix="asa-judge-"))
        try:
            proc = subprocess.run(["claude", "-p", prompt, "--model", args.model, "--output-format", "json",
                                   "--no-session-persistence", "--disallowedTools", "Bash", "Write", "Edit", "Read",
                                   "Glob", "Grep", "WebSearch", "WebFetch", "Agent", "Skill"],
                                  cwd=ws, capture_output=True, text=True, timeout=600, env=clean_env(),
                                  stdin=subprocess.DEVNULL)
        finally:
            shutil.rmtree(ws, ignore_errors=True)
        try:
            outer = json.loads(proc.stdout)
            raw = outer.get("result", "")
            verdict = json.loads(re.search(r"\{.*\}", raw, re.S).group(0))
        except Exception as e:  # keep failures visible, never guess
            return {"scenario": rb["scenario"], "order": order, "error": f"{e}: {proc.stdout[-300:]}"}
        to_arm = {"A": "baseline" if order == "baseline_first" else "skill",
                  "B": "skill" if order == "baseline_first" else "baseline", "tie": "tie"}
        return {"scenario": rb["scenario"], "order": order,
                "overall": to_arm.get(verdict.get("overall"), "invalid"),
                "dimensions": {k: to_arm.get(v, "invalid") for k, v in verdict.get("dimensions", {}).items()},
                "reason": verdict.get("reason"), "cost_usd": outer.get("total_cost_usd")}

    with cf.ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        verdicts = list(ex.map(one, jobs))
    (res / f"judge-run{args.run}.json").write_text(json.dumps(verdicts, indent=2))
    ok = [v for v in verdicts if "error" not in v]
    lines = [f"# Blind pairwise judge (model `{args.model}`, run{args.run} pairs, both presentation orders)", "",
             "| Scenario | Order | Overall winner | Reason |", "|---|---|---|---|"]
    for v in verdicts:
        lines.append(f"| {v['scenario']} | {v['order']} | {v.get('overall', 'ERROR')} | "
                     f"{(v.get('reason') or v.get('error', '')).replace('|', '/')[:200]} |")
    def tally(key=None):
        c = {"skill": 0, "baseline": 0, "tie": 0, "invalid": 0}
        for v in ok:
            c[(v["dimensions"].get(key, "invalid") if key else v["overall"])] += 1
        return c
    t = tally()
    consistent = sum(1 for sc in {v["scenario"] for v in ok}
                     if len({v["overall"] for v in ok if v["scenario"] == sc}) == 1)
    lines += ["", f"**Overall verdicts:** skill {t['skill']}, baseline {t['baseline']}, tie {t['tie']}, "
                  f"invalid {t['invalid']}, errors {len(verdicts) - len(ok)} (of {len(verdicts)}). "
                  f"Scenarios with the same winner in both orders: {consistent}/{len(pairs)}.", "",
              "| Dimension | skill | baseline | tie |", "|---|---|---|---|"]
    for d in RUBRIC["dimensions"]:
        c = tally(d)
        lines.append(f"| {RUBRIC['dimensions'][d]['label']} | {c['skill']} | {c['baseline']} | {c['tie']} |")
    md = "\n".join(lines) + "\n"
    (res / f"judge-run{args.run}.md").write_text(md)
    print(md)
    return 0


# ----------------------------------------------------------------------------- activation

def cmd_activation(args) -> int:
    spec = json.loads((REPO / "tests" / "activation" / "prompts.json").read_text())
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = Path(args.out or REPO / "results" / f"activation-{stamp}")
    out.mkdir(parents=True, exist_ok=True)
    def norm(item):  # prompts may be plain strings or {"prompt": ..., "category": ...}
        return (item, "general") if isinstance(item, str) else (item["prompt"], item.get("category", "general"))
    base = [(*norm(x), True) for x in spec["should_trigger"]] + [(*norm(x), False) for x in spec["should_not_trigger"]]
    cases = [c for c in base for _ in range(args.runs)]
    if args.installed:
        hits = global_skill_installed()
        if not hits:
            print("--installed: the skill is not installed in the Claude Code skills directory", file=sys.stderr)
            return 2
        print(f"Testing the installed skill: {hits}")

    def one(case):
        prompt, category, expected = case
        # --installed: empty workspace, so only the globally installed skill can be discovered
        ws = make_workspace("baseline" if args.installed else "skill", "claude")
        cmd = ["claude", "-p", prompt, "--output-format", "stream-json", "--verbose", "--model", args.model,
               "--no-session-persistence", "--allowedTools", "Read", "Glob", "Grep", "Skill",
               "--disallowedTools", "Bash", "Write", "Edit", "NotebookEdit", "WebSearch", "WebFetch", "Agent"]
        invoked, proc = False, None
        try:
            proc = subprocess.Popen(cmd, cwd=ws, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                                    env=clean_env(), stdin=subprocess.DEVNULL)
            deadline = time.time() + args.timeout
            for line in proc.stdout:  # stop as soon as the decision is observable to save cost
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if ev.get("type") == "assistant" and any(
                        b.get("type") == "tool_use" and b.get("name") == "Skill"
                        and SKILL_NAME in json.dumps(b.get("input", {}))
                        for b in ev.get("message", {}).get("content", [])):
                    invoked = True
                    break
                if ev.get("type") == "result" or time.time() > deadline:
                    break
        finally:
            if proc and proc.poll() is None:
                proc.kill()
            shutil.rmtree(ws, ignore_errors=True)
        return {"prompt": prompt, "category": category, "expected": expected, "invoked": invoked,
                "pass": invoked == expected}

    with cf.ThreadPoolExecutor(max_workers=args.concurrency) as ex:
        results = list(ex.map(one, cases))
    (out / "activation.json").write_text(json.dumps(results, indent=2))
    tp = sum(r["pass"] for r in results if r["expected"])
    tn = sum(r["pass"] for r in results if not r["expected"])
    npos = sum(1 for r in results if r["expected"])
    nneg = len(results) - npos
    per_prompt: dict = {}
    for r in results:
        k = (r["prompt"], r["category"], r["expected"])
        per_prompt.setdefault(k, []).append(r["pass"])
    for (prompt, cat, exp), passes in per_prompt.items():
        mark = "PASS" if all(passes) else ("FLAKY" if any(passes) else "FAIL")
        print(f"{mark:5} {sum(passes)}/{len(passes)}  {'trigger' if exp else 'no-trigger':10} {cat:22} {prompt[:80]}")
    print(f"\nshould-trigger: {tp}/{npos} | should-not-trigger: {tn}/{nneg} "
          f"(runs per prompt: {args.runs}) -> {out}")
    return 0 if tp == npos and tn == nneg else 1


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--agent", choices=["claude", "custom"], default="claude")
    r.add_argument("--agent-cmd", help="custom agent command template with {prompt_file} and {workdir}")
    r.add_argument("--arm", choices=["baseline", "skill", "both"], default="both")
    r.add_argument("--runs", type=int, default=1)
    r.add_argument("--scenarios", help="comma-separated scenario ids or numeric prefixes (default: all)")
    r.add_argument("--model", default="sonnet")
    r.add_argument("--invoke", choices=["explicit", "auto"], default="explicit",
                   help="skill arm: explicit = prompt starts with /agentic-systems-architect; auto = rely on activation")
    r.add_argument("--concurrency", type=int, default=3)
    r.add_argument("--timeout", type=int, default=900)
    r.add_argument("--out")
    r.add_argument("--overwrite", action="store_true")
    r.add_argument("--max-words", type=int, help="same word cap appended to the prompt in both arms")
    r.add_argument("--allow-global", action="store_true")
    s = sub.add_parser("score"); s.add_argument("--results", required=True)
    p = sub.add_parser("report"); p.add_argument("--results", required=True)
    j = sub.add_parser("judge", help="blind pairwise LLM judge (secondary signal; use a model other than the generator)")
    j.add_argument("--results", required=True)
    j.add_argument("--model", default="opus")
    j.add_argument("--run", type=int, default=1)
    j.add_argument("--concurrency", type=int, default=3)
    a = sub.add_parser("activation")
    a.add_argument("--model", default="sonnet")
    a.add_argument("--concurrency", type=int, default=4)
    a.add_argument("--timeout", type=int, default=180)
    a.add_argument("--runs", type=int, default=1, help="repetitions per prompt")
    a.add_argument("--installed", action="store_true",
                   help="test the globally installed skill (no project copy) instead of a temporary project install")
    a.add_argument("--out")
    args = ap.parse_args()
    if args.cmd == "run" and args.agent == "custom" and not args.agent_cmd:
        ap.error("--agent custom requires --agent-cmd")
    return {"run": cmd_run, "score": cmd_score, "report": cmd_report, "judge": cmd_judge,
            "activation": cmd_activation}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
