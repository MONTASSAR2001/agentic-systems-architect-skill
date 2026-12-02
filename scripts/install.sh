#!/usr/bin/env bash
# Cross-platform installer for the agentic-systems-architect Agent Skill.
#
# One canonical source (skills/agentic-systems-architect) is linked (or copied) into each
# agent's skill directory. The installer only ever creates, replaces, or removes entries
# that it can prove it owns: a symlink pointing at the canonical source, or a copy that
# contains the ownership marker file. Anything else at a target path is left untouched.
#
# Usage:
#   scripts/install.sh install   [--scope global|project] [--project DIR] [--targets LIST] [--mode link|copy] [--dry-run]
#   scripts/install.sh uninstall [--scope global|project] [--project DIR] [--targets LIST] [--dry-run]
#   scripts/install.sh status    [--scope global|project] [--project DIR]
#   scripts/install.sh targets   # list target names and paths
#
# Targets (global scope):
#   claude        ${CLAUDE_CONFIG_DIR:-~/.claude}/skills     Claude Code
#   agents        ~/.agents/skills                           Codex, Cursor, Gemini CLI, VS Code/GitHub Copilot
#   antigravity   ~/.gemini/config/skills                    Google Antigravity (app, IDE, CLI)
#   cursor        ~/.cursor/skills                           Cursor-only location (optional)
#   copilot       ~/.copilot/skills                          VS Code / Copilot-only location (optional)
#   gemini        ~/.gemini/skills                           Gemini CLI-only location (optional)
#   antigravity-legacy ~/.gemini/antigravity/skills          Antigravity IDE legacy location (optional)
# Targets (project scope):
#   claude        <project>/.claude/skills                   Claude Code
#   agents        <project>/.agents/skills                   Codex, Cursor, Gemini CLI, Copilot, Antigravity
#
# Default --targets: "auto" = the default targets (claude, agents, antigravity for global;
# claude, agents for project) whose tool appears to be present on this machine.

set -euo pipefail

SKILL_NAME="agentic-systems-architect"
MARKER=".${SKILL_NAME}.install"
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
SOURCE_DIR="${REPO_ROOT}/skills/${SKILL_NAME}"

ACTION="${1:-}"; shift || true
SCOPE="global"; PROJECT_DIR=""; TARGETS="auto"; MODE="link"; DRY_RUN=0

die()  { echo "error: $*" >&2; exit 2; }
note() { echo "  $*"; }
run()  { if [[ $DRY_RUN -eq 1 ]]; then echo "  [dry-run] $*"; else "$@"; fi; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --scope)   SCOPE="${2:-}"; shift 2 ;;
    --project) PROJECT_DIR="${2:-}"; shift 2 ;;
    --targets) TARGETS="${2:-}"; shift 2 ;;
    --mode)    MODE="${2:-}"; shift 2 ;;
    --dry-run) DRY_RUN=1; shift ;;
    -h|--help) sed -n '2,30p' "$0"; exit 0 ;;
    *) die "unknown option: $1" ;;
  esac
done

[[ -f "${SOURCE_DIR}/SKILL.md" ]] || die "canonical skill not found at ${SOURCE_DIR}"
[[ "$SCOPE" == "global" || "$SCOPE" == "project" ]] || die "--scope must be global or project"
[[ "$MODE" == "link" || "$MODE" == "copy" ]] || die "--mode must be link or copy"
if [[ "$SCOPE" == "project" ]]; then
  [[ -n "$PROJECT_DIR" ]] || PROJECT_DIR="$(pwd)"
  [[ -d "$PROJECT_DIR" ]] || die "project directory does not exist: $PROJECT_DIR"
  PROJECT_DIR="$(cd "$PROJECT_DIR" && pwd -P)"
fi

CLAUDE_HOME="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"

target_dir() {  # $1 = target name -> skills directory for the current scope
  if [[ "$SCOPE" == "global" ]]; then
    case "$1" in
      claude)             echo "${CLAUDE_HOME}/skills" ;;
      agents)             echo "$HOME/.agents/skills" ;;
      antigravity)        echo "$HOME/.gemini/config/skills" ;;
      cursor)             echo "$HOME/.cursor/skills" ;;
      copilot)            echo "$HOME/.copilot/skills" ;;
      gemini)             echo "$HOME/.gemini/skills" ;;
      antigravity-legacy) echo "$HOME/.gemini/antigravity/skills" ;;
      *) return 1 ;;
    esac
  else
    case "$1" in
      claude) echo "${PROJECT_DIR}/.claude/skills" ;;
      agents) echo "${PROJECT_DIR}/.agents/skills" ;;
      *) return 1 ;;
    esac
  fi
}

target_tools() {
  case "$1" in
    claude) echo "Claude Code" ;;
    agents) echo "Codex, Cursor, Gemini CLI, VS Code/GitHub Copilot$([[ $SCOPE == project ]] && echo ', Antigravity')" ;;
    antigravity) echo "Antigravity (app, IDE, CLI)" ;;
    cursor) echo "Cursor" ;; copilot) echo "VS Code/GitHub Copilot" ;; gemini) echo "Gemini CLI" ;;
    antigravity-legacy) echo "Antigravity IDE (legacy path)" ;;
  esac
}

tool_present() {  # heuristic presence check for auto mode
  case "$1" in
    claude) [[ -d "$CLAUDE_HOME" ]] || command -v claude >/dev/null 2>&1 ;;
    agents) [[ -d "$HOME/.agents" || -d "$HOME/.codex" || -d "$HOME/.cursor" || -d "$HOME/.copilot" || -d "$HOME/.gemini" ]] \
              || command -v codex >/dev/null 2>&1 || command -v cursor >/dev/null 2>&1 \
              || command -v gemini >/dev/null 2>&1 || command -v code >/dev/null 2>&1 ;;
    antigravity) [[ -d "$HOME/.gemini/antigravity" || -d "$HOME/.gemini/config" ]] || command -v antigravity >/dev/null 2>&1 || command -v agy >/dev/null 2>&1 ;;
    *) return 0 ;;
  esac
}

resolve_targets() {
  local list
  if [[ "$TARGETS" == "auto" ]]; then
    if [[ "$SCOPE" == "global" ]]; then list="claude agents antigravity"; else list="claude agents"; fi
    for t in $list; do
      if [[ "$SCOPE" == "project" ]] || tool_present "$t"; then echo "$t"; fi
    done
  else
    for t in ${TARGETS//,/ }; do
      target_dir "$t" >/dev/null || die "unknown target '$t' for scope $SCOPE"
      echo "$t"
    done
  fi
}

# Ownership: 0 = ours (link), 1 = ours (copy), 2 = absent, 3 = foreign
ownership() {
  local p="$1"
  if [[ -L "$p" ]]; then
    local resolved; resolved="$(cd "$p" 2>/dev/null && pwd -P || true)"
    [[ "$resolved" == "$SOURCE_DIR" ]] && return 0
    return 3
  elif [[ -d "$p" && -f "$p/$MARKER" ]]; then
    return 1
  elif [[ -e "$p" ]]; then
    return 3
  fi
  return 2
}

install_one() {
  local t="$1" dir dest
  dir="$(target_dir "$t")"; dest="${dir}/${SKILL_NAME}"
  echo "[$t] $dest  ($(target_tools "$t"))"
  local own=0; ownership "$dest" || own=$?
  case $own in
    0) if [[ "$MODE" == "link" ]]; then note "already installed (symlink) - nothing to do"; return 0; fi
       run rm "$dest" ;;
    1) note "replacing previous copy installed by this tool"; run rm -rf -- "$dest" ;;
    3) note "SKIPPED: '$dest' exists and was not installed by this tool. Remove or rename it manually."; SKIPPED=$((SKIPPED+1)); return 0 ;;
  esac
  run mkdir -p "$dir"
  if [[ "$MODE" == "link" ]]; then
    run ln -s "$SOURCE_DIR" "$dest"
    note "linked -> $SOURCE_DIR"
  else
    run cp -R "$SOURCE_DIR" "$dest"
    if [[ $DRY_RUN -eq 0 ]]; then
      printf 'source=%s\ninstalled=%s\n' "$SOURCE_DIR" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" > "$dest/$MARKER"
    fi
    note "copied (re-run install after updating the canonical source)"
  fi
}

uninstall_one() {
  local t="$1" dest
  dest="$(target_dir "$t")/${SKILL_NAME}"
  echo "[$t] $dest"
  local own=0; ownership "$dest" || own=$?
  case $own in
    0) run rm "$dest"; note "removed symlink" ;;
    1) run rm -rf -- "$dest"; note "removed copy" ;;
    2) note "not installed" ;;
    3) note "SKIPPED: not installed by this tool - left untouched"; SKIPPED=$((SKIPPED+1)) ;;
  esac
}

status_one() {
  local t="$1" dest state
  dest="$(target_dir "$t")/${SKILL_NAME}"
  local own=0; ownership "$dest" || own=$?
  case $own in
    0) state="installed (symlink)" ;; 1) state="installed (copy)" ;;
    2) state="not installed" ;; 3) state="CONFLICT: foreign entry" ;;
  esac
  local present="no"; tool_present "$t" && present="yes"
  printf '  %-19s %-26s tool-detected=%-3s %s\n' "$t" "$state" "$present" "$dest"
}

all_targets() { if [[ "$SCOPE" == "global" ]]; then echo "claude agents antigravity cursor copilot gemini antigravity-legacy"; else echo "claude agents"; fi; }

SKIPPED=0
case "$ACTION" in
  install)
    echo "Installing ${SKILL_NAME} (scope=${SCOPE}, mode=${MODE}) from ${SOURCE_DIR}"
    mapfile -t chosen < <(resolve_targets)
    [[ ${#chosen[@]} -gt 0 ]] || die "no targets selected (no supported tool detected; pass --targets explicitly)"
    for t in "${chosen[@]}"; do install_one "$t"; done
    if [[ " ${chosen[*]} " == *" claude "* && " ${chosen[*]} " == *" agents "* ]]; then
      echo "note: Cursor and VS Code also read .claude/skills, so they may list this skill twice (same content)."
    fi
    if [[ "$SCOPE" == "project" && "$MODE" == "link" ]]; then
      echo "note: project symlinks point to an absolute path on this machine; use --mode copy if you will commit them."
    fi
    echo "Done. Discovery must still be verified per tool - see docs/COMPATIBILITY.md."
    ;;
  uninstall)
    echo "Uninstalling ${SKILL_NAME} (scope=${SCOPE})"
    if [[ "$TARGETS" == "auto" ]]; then mapfile -t chosen < <(all_targets | tr ' ' '\n'); else mapfile -t chosen < <(resolve_targets); fi
    for t in "${chosen[@]}"; do uninstall_one "$t"; done
    ;;
  status)
    echo "Status for ${SKILL_NAME} (scope=${SCOPE}); canonical source: ${SOURCE_DIR}"
    for t in $(all_targets); do status_one "$t"; done
    ;;
  targets)
    for s in global project; do SCOPE=$s; [[ $s == project ]] && PROJECT_DIR="<project>"
      for t in $(all_targets); do printf '%-8s %-19s %-45s %s\n' "$s" "$t" "$(target_dir "$t")" "$(target_tools "$t")"; done; done
    ;;
  *) sed -n '2,30p' "$0"; exit 2 ;;
esac

[[ $SKIPPED -eq 0 ]] || { echo "warning: ${SKIPPED} target(s) skipped because of foreign entries." >&2; exit 1; }
