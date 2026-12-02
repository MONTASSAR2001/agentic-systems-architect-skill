#!/usr/bin/env python3
"""Structural and regression validation for the agentic-systems-architect skill.

Checks (each reported PASS/FAIL/WARN):
  - Agent Skills spec: SKILL.md exists, YAML frontmatter parses, name rules, name == dir,
    description 1..1024 chars, compatibility <= 500, metadata is str->str, only spec fields
  - Description quality: states capabilities and activation conditions ("Use when")
  - Size budgets (context consumption regression): SKILL.md lines/tokens, per-file and total
  - Every relative link in every Markdown file resolves; no orphan files in the skill
  - Every reference/template/example is linked from SKILL.md (progressive disclosure index)
  - No duplicated paragraphs across files
  - Regression invariants: required concepts present, forbidden/unsafe guidance absent
  - Benchmark leakage guard: no test/expected-criteria content inside the skill folder
  - Benchmark suite integrity: >= 12 scenarios, each with a valid criteria file,
    mandatory anti-overengineering cases present

Usage: python3 tests/validate-skill.py [--skill PATH] [--json]
Exit code 0 when there are no FAILs.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

try:
    import yaml  # PyYAML
except ImportError:  # pragma: no cover
    print("PyYAML is required: pip install pyyaml", file=sys.stderr)
    sys.exit(2)

REPO = Path(__file__).resolve().parent.parent
DEFAULT_SKILL = REPO / "skills" / "agentic-systems-architect"
BUDGETS = json.loads((REPO / "tests" / "budgets.json").read_text())

SPEC_FIELDS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")

results: list[tuple[str, str, str]] = []  # (status, check, detail)


def record(ok: bool | None, check: str, detail: str = "") -> None:
    status = "PASS" if ok else ("WARN" if ok is None else "FAIL")
    results.append((status, check, detail))


def est_tokens(text: str) -> int:
    return len(text) // 4  # rough, provider-independent estimate


def parse_frontmatter(text: str):
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---", 4)
    if end == -1:
        return None, text
    return yaml.safe_load(text[4:end]), text[end + 4 :]


def check_spec(skill: Path) -> str:
    skill_md = skill / "SKILL.md"
    record(skill_md.is_file(), "SKILL.md exists", str(skill_md))
    if not skill_md.is_file():
        return ""
    text = skill_md.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except yaml.YAMLError as e:
        record(False, "frontmatter is valid YAML", str(e))
        return text
    record(isinstance(fm, dict), "frontmatter is valid YAML mapping")
    if not isinstance(fm, dict):
        return text

    name = fm.get("name", "")
    record(isinstance(name, str) and 1 <= len(name) <= 64 and bool(NAME_RE.match(name)),
           "name: 1-64 chars, lowercase/digits/single hyphens", repr(name))
    record(name == skill.name, "name matches directory", f"{name!r} vs {skill.name!r}")

    desc = fm.get("description", "")
    record(isinstance(desc, str) and 1 <= len(desc) <= 1024, "description: 1-1024 chars", f"{len(desc)} chars")
    record(bool(re.search(r"\bUse (it )?when\b", desc)), "description states activation conditions ('Use when')")
    caps = ["agent", "multi-agent", "RAG", "GraphRAG", "MCP", "eval"]
    missing = [c for c in caps if c.lower() not in desc.lower()]
    record(not missing, "description names core capabilities", f"missing: {missing}" if missing else "")
    record(len(desc) <= BUDGETS["description_max_chars"], "description within Claude Code listing cap",
           f"{len(desc)} <= {BUDGETS['description_max_chars']}")
    record("<" not in desc and ">" not in desc, "description has no angle brackets (rendering)")

    if "compatibility" in fm:
        record(1 <= len(str(fm["compatibility"])) <= 500, "compatibility <= 500 chars")
    if "metadata" in fm:
        md = fm["metadata"]
        record(isinstance(md, dict) and all(isinstance(k, str) and isinstance(v, str) for k, v in md.items()),
               "metadata is a string->string map")
    extra = set(fm) - SPEC_FIELDS
    record(not extra, "frontmatter uses only portable spec fields", f"non-portable: {sorted(extra)}" if extra else "")

    lines = text.count("\n") + 1
    record(lines <= BUDGETS["skill_md_max_lines"], "SKILL.md line budget", f"{lines} <= {BUDGETS['skill_md_max_lines']}")
    toks = est_tokens(body)
    record(toks <= BUDGETS["skill_md_body_max_tokens"], "SKILL.md body token budget (est.)",
           f"~{toks} <= {BUDGETS['skill_md_body_max_tokens']}")
    return text


def check_files(skill: Path, skill_text: str) -> None:
    md_files = sorted(skill.rglob("*.md"))
    all_files = sorted(p for p in skill.rglob("*") if p.is_file())
    linked: set[Path] = set()
    broken = []
    for md in md_files:
        for target in LINK_RE.findall(md.read_text(encoding="utf-8")):
            if re.match(r"^[a-z]+://", target) or target.startswith("#") or target.startswith("mailto:"):
                continue
            path = (md.parent / target.split("#")[0]).resolve()
            if not path.exists():
                broken.append(f"{md.relative_to(skill)} -> {target}")
            else:
                linked.add(path)
    record(not broken, "all relative links resolve", "; ".join(broken))

    # Every reference/template/example must be linked directly from SKILL.md (one level deep)
    skill_links = {(skill / t.split("#")[0]).resolve() for t in LINK_RE.findall(skill_text)
                   if not re.match(r"^[a-z]+://", t)}
    unindexed = [str(p.relative_to(skill)) for p in all_files
                 if p.name != "SKILL.md" and p.resolve() not in skill_links]
    record(not unindexed, "every file is linked from SKILL.md", ", ".join(unindexed))

    for sub in ("references", "templates", "examples"):
        record((skill / sub).is_dir() and any((skill / sub).glob("*.md")), f"{sub}/ present and non-empty")

    # Size budgets per file and total
    over = []
    total = 0
    for f in md_files:
        t = est_tokens(f.read_text(encoding="utf-8"))
        total += t
        if f.name != "SKILL.md" and t > BUDGETS["file_max_tokens"]:
            over.append(f"{f.relative_to(skill)} ~{t}")
    record(not over, "per-file token budget", ", ".join(over) or f"max {BUDGETS['file_max_tokens']}")
    record(total <= BUDGETS["skill_total_max_tokens"], "total skill token budget (est.)",
           f"~{total} <= {BUDGETS['skill_total_max_tokens']}")

    # Duplicate paragraphs (>= 160 chars) across files
    seen: dict[str, Path] = {}
    dups = []
    for f in md_files:
        for para in re.split(r"\n\s*\n", f.read_text(encoding="utf-8")):
            norm = " ".join(para.split())
            if len(norm) < 160 or norm.startswith("|") or norm.startswith("```"):
                continue
            if norm in seen and seen[norm] != f:
                dups.append(f"{seen[norm].relative_to(skill)} & {f.relative_to(skill)}")
            seen.setdefault(norm, f)
    record(not dups, "no duplicated paragraphs across files", "; ".join(dups))

    # Leakage guard: benchmark answers must never ship inside the skill
    leaks = [str(p.relative_to(skill)) for p in all_files
             if "expected-criteria" in str(p) or p.suffix == ".json" or "scenario" in p.name]
    record(not leaks, "no benchmark/test artifacts inside the skill", ", ".join(leaks))


def check_invariants(skill: Path, skill_text: str) -> None:
    inv = json.loads((REPO / "tests" / "invariants.json").read_text())
    corpus = {p: p.read_text(encoding="utf-8") for p in skill.rglob("*.md")}
    joined = "\n".join(corpus.values())
    for item in inv["required_in_skill_md"]:
        record(re.search(item["pattern"], skill_text, re.I | re.M) is not None,
               f"SKILL.md invariant: {item['why']}")
    for item in inv["required_anywhere"]:
        record(re.search(item["pattern"], joined, re.I | re.M) is not None, f"skill invariant: {item['why']}")
    for item in inv["forbidden_anywhere"]:
        hits = [str(p.relative_to(skill)) for p, t in corpus.items() if re.search(item["pattern"], t, re.I | re.M)]
        record(not hits, f"forbidden guidance absent: {item['why']}", ", ".join(hits))


def check_benchmark_suite() -> None:
    scen_dir = REPO / "tests" / "scenarios"
    crit_dir = REPO / "tests" / "expected-criteria"
    scenarios = sorted(scen_dir.glob("*.md"))
    record(len(scenarios) >= 12, "at least 12 benchmark scenarios", f"{len(scenarios)} found")
    rubric = json.loads((REPO / "tests" / "rubric.json").read_text())
    weights = sum(d["weight"] for d in rubric["dimensions"].values())
    record(weights == 100, "rubric weights sum to 100", str(weights))
    bad = []
    tags = set()
    for s in scenarios:
        c = crit_dir / (s.stem + ".json")
        if not c.is_file():
            bad.append(f"{s.name}: missing criteria")
            continue
        try:
            crit = json.loads(c.read_text())
        except json.JSONDecodeError as e:
            bad.append(f"{c.name}: {e}")
            continue
        for key in ("id", "requirements", "expected_decisions", "acceptable_alternatives",
                    "unnecessary_components", "critical_failures", "checks"):
            if key not in crit:
                bad.append(f"{c.name}: missing '{key}'")
        for chk in crit.get("checks", []):
            if chk.get("dimension") not in rubric["dimensions"]:
                bad.append(f"{c.name}: unknown dimension {chk.get('dimension')}")
        tags.update(crit.get("tags", []))
    record(not bad, "every scenario has a valid criteria file", "; ".join(bad))
    required = {"reject-multi-agent-faq", "reject-graphrag-flat-docs", "reject-microservices-mvp",
                "reject-kubernetes-low-traffic", "reject-unneeded-vector-db", "reject-unneeded-framework"}
    record(required <= tags, "mandatory anti-overengineering tests present", f"missing: {sorted(required - tags)}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", type=Path, default=DEFAULT_SKILL)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    skill = args.skill.resolve()

    text = check_spec(skill)
    if text:
        check_files(skill, text)
        check_invariants(skill, text)
    check_benchmark_suite()

    if args.json:
        print(json.dumps([{"status": s, "check": c, "detail": d} for s, c, d in results], indent=2))
    else:
        for s, c, d in results:
            print(f"{s:4}  {c}" + (f"  [{d}]" if d and s != "PASS" or (d and len(d) < 60) else ""))
    fails = sum(1 for s, _, _ in results if s == "FAIL")
    print(f"\n{len(results)} checks: {len(results) - fails} passed/warned, {fails} failed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
