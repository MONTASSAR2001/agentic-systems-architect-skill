#!/usr/bin/env bash
# One-command validation: structure + regressions, installer tests, script syntax,
# optional external validators when available. No network or model calls.
set -uo pipefail
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
cd "$REPO"
status=0
step() { echo; echo "== $1"; }

step "Structural and regression validation (tests/validate-skill.py)"
python3 tests/validate-skill.py || status=1

step "Installer tests (sandboxed HOME)"
bash tests/test_install.sh || status=1

step "Script syntax"
for f in scripts/*.sh tests/*.sh; do bash -n "$f" && echo "ok  $f" || { echo "FAIL $f"; status=1; }; done
python3 -m py_compile tests/validate-skill.py tests/benchmark.py && echo "ok  python files compile" || status=1

step "Benchmark scorer self-test (no model calls)"
python3 tests/test_scorer.py || status=1

step "Optional external validators"
if command -v shellcheck >/dev/null 2>&1; then shellcheck -S warning scripts/*.sh tests/*.sh || status=1
else echo "skip  shellcheck not installed"; fi
if command -v skills-ref >/dev/null 2>&1; then skills-ref validate skills/agentic-systems-architect || status=1
else echo "skip  skills-ref not installed (pip install skills-ref / see agentskills.io)"; fi
if command -v claude >/dev/null 2>&1; then
  claude plugin validate skills 2>&1 | tail -5 || echo "note: 'claude plugin validate' unavailable or failed (non-blocking)"
else echo "skip  claude CLI not installed"; fi

echo
if [[ $status -eq 0 ]]; then echo "VALIDATION PASSED"; else echo "VALIDATION FAILED"; fi
exit $status
