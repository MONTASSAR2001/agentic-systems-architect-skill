#!/usr/bin/env bash
# Installer tests. Everything runs inside a throwaway fake HOME; the real home directory and
# real skill folders are never touched.
set -uo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
INSTALL="$REPO/scripts/install.sh"
SRC="$REPO/skills/agentic-systems-architect"
SANDBOX="$(mktemp -d)"
trap 'rm -rf "$SANDBOX"' EXIT

PASS=0; FAIL=0
ok()   { echo "PASS  $1"; PASS=$((PASS+1)); }
bad()  { echo "FAIL  $1"; FAIL=$((FAIL+1)); }
check() { if eval "$2"; then ok "$1"; else bad "$1"; fi; }

export HOME="$SANDBOX/home"
unset CLAUDE_CONFIG_DIR
mkdir -p "$HOME/.claude/skills/existing-skill" "$HOME/.agents/skills/other-skill" "$HOME/.gemini/config"
echo "---\nname: existing-skill\n---" > "$HOME/.claude/skills/existing-skill/SKILL.md"
echo "keep" > "$HOME/.agents/skills/other-skill/SKILL.md"

# 1. Global install (link mode, explicit targets)
bash "$INSTALL" install --targets claude,agents,antigravity >/dev/null 2>&1
check "global link into claude target"      "[[ -L $HOME/.claude/skills/agentic-systems-architect ]]"
check "global link into agents target"      "[[ -L $HOME/.agents/skills/agentic-systems-architect ]]"
check "global link into antigravity target" "[[ -L $HOME/.gemini/config/skills/agentic-systems-architect ]]"
check "link resolves to canonical source"   "[[ \$(cd $HOME/.claude/skills/agentic-systems-architect && pwd -P) == $SRC ]]"
check "SKILL.md readable through link"      "[[ -f $HOME/.agents/skills/agentic-systems-architect/SKILL.md ]]"
check "existing skills preserved"           "[[ -f $HOME/.claude/skills/existing-skill/SKILL.md && -f $HOME/.agents/skills/other-skill/SKILL.md ]]"

# 2. Idempotent re-install
out="$(bash "$INSTALL" install --targets claude 2>&1)"
check "re-install is a no-op"               "grep -q 'already installed' <<<\"\$out\""

# 3. Status reports installation
out="$(bash "$INSTALL" status 2>&1)"
check "status shows installed symlink"      "grep -q 'claude .*installed (symlink)' <<<\"\$out\""

# 4. Foreign entry is never overwritten
mkdir -p "$HOME/.cursor/skills/agentic-systems-architect"; echo "user content" > "$HOME/.cursor/skills/agentic-systems-architect/notes.txt"
bash "$INSTALL" install --targets cursor >/dev/null 2>&1; rc=$?
check "foreign entry skipped with non-zero exit" "[[ $rc -ne 0 ]]"
check "foreign entry content untouched"     "[[ \$(cat $HOME/.cursor/skills/agentic-systems-architect/notes.txt) == 'user content' ]]"
bash "$INSTALL" uninstall --targets cursor >/dev/null 2>&1
check "uninstall leaves foreign entry"      "[[ -f $HOME/.cursor/skills/agentic-systems-architect/notes.txt ]]"

# 5. Uninstall removes only our links
bash "$INSTALL" uninstall --targets claude,agents,antigravity >/dev/null 2>&1
check "uninstall removed our links"         "[[ ! -e $HOME/.claude/skills/agentic-systems-architect && ! -e $HOME/.agents/skills/agentic-systems-architect && ! -e $HOME/.gemini/config/skills/agentic-systems-architect ]]"
check "uninstall kept other skills"         "[[ -f $HOME/.claude/skills/existing-skill/SKILL.md && -f $HOME/.agents/skills/other-skill/SKILL.md ]]"
check "canonical source intact"             "[[ -f $SRC/SKILL.md ]]"

# 6. Project scope, copy mode
PROJ="$SANDBOX/project"; mkdir -p "$PROJ"
bash "$INSTALL" install --scope project --project "$PROJ" --mode copy >/dev/null 2>&1
check "project copy into .claude/skills"    "[[ -d $PROJ/.claude/skills/agentic-systems-architect && ! -L $PROJ/.claude/skills/agentic-systems-architect ]]"
check "project copy into .agents/skills"    "[[ -f $PROJ/.agents/skills/agentic-systems-architect/SKILL.md ]]"
check "copy carries ownership marker"       "[[ -f $PROJ/.agents/skills/agentic-systems-architect/.agentic-systems-architect.install ]]"
check "copy content matches source"         "diff -rq --exclude=.agentic-systems-architect.install $SRC $PROJ/.agents/skills/agentic-systems-architect >/dev/null"
bash "$INSTALL" install --scope project --project "$PROJ" --mode copy >/dev/null 2>&1
check "copy re-install replaces own copy"   "[[ -f $PROJ/.claude/skills/agentic-systems-architect/SKILL.md ]]"
bash "$INSTALL" uninstall --scope project --project "$PROJ" >/dev/null 2>&1
check "project uninstall removes copies"    "[[ ! -e $PROJ/.claude/skills/agentic-systems-architect && ! -e $PROJ/.agents/skills/agentic-systems-architect ]]"

# 7. CLAUDE_CONFIG_DIR is honored
export CLAUDE_CONFIG_DIR="$SANDBOX/alt-claude"; mkdir -p "$CLAUDE_CONFIG_DIR"
bash "$INSTALL" install --targets claude >/dev/null 2>&1
check "CLAUDE_CONFIG_DIR target used"       "[[ -L $CLAUDE_CONFIG_DIR/skills/agentic-systems-architect ]]"
bash "$INSTALL" uninstall --targets claude >/dev/null 2>&1
unset CLAUDE_CONFIG_DIR

# 8. Dry run changes nothing
bash "$INSTALL" install --targets claude,agents --dry-run >/dev/null 2>&1
check "dry-run creates nothing"             "[[ ! -e $HOME/.claude/skills/agentic-systems-architect && ! -e $HOME/.agents/skills/agentic-systems-architect ]]"

# 9. Bad input rejected
bash "$INSTALL" install --targets nonsense >/dev/null 2>&1; rc=$?
check "unknown target rejected"             "[[ $rc -ne 0 ]]"

echo; echo "installer tests: $PASS passed, $FAIL failed"
[[ $FAIL -eq 0 ]]
