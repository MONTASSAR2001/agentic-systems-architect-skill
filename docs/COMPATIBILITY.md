# Cross-Platform Compatibility

The skill uses only the portable [Agent Skills](https://agentskills.io/specification) frontmatter fields (`name`, `description`, `license`, `metadata`), so the same `SKILL.md` works everywhere below. Platform differences are limited to **where** the folder must be placed and **how** it is invoked; the installer (`scripts/install.sh`) handles placement.

Paths were taken from official documentation on **2026-12-01** (see [SOURCES.md](SOURCES.md)). The "Verified here" column records what was actually tested on the build machine (Linux, 2026-12-01).

## Matrix

| Platform | Global (user) path | Project path | Manual invocation | Auto-activation | Verified here |
|---|---|---|---|---|---|
| **Claude Code** | `$CLAUDE_CONFIG_DIR/skills/` (default `~/.claude/skills/`) | `.claude/skills/` (start dir up to repo root) | `/agentic-systems-architect` | Yes (description match) | Project path: **verified** (listed in session init; explicit invocation loads it; activation suite - see BENCHMARK.md). Global path: see AUDIT.md |
| **OpenAI Codex** | `~/.agents/skills/` | `.agents/skills/` (CWD up to repo root) | `$agentic-systems-architect` or `/skills` | Yes | **Not verified** (Codex not installed). Docs state symlinked skill folders are supported |
| **Cursor** | `~/.agents/skills/`, `~/.cursor/skills/` (also reads `~/.claude/skills/`, `~/.codex/skills/`) | `.agents/skills/`, `.cursor/skills/` (also `.claude/skills/`, `.codex/skills/`) | `/` then skill name | Yes | **Not verified** (Cursor not installed) |
| **VS Code / GitHub Copilot** | `~/.copilot/skills/`, `~/.claude/skills/`, `~/.agents/skills/` | `.github/skills/`, `.claude/skills/`, `.agents/skills/` | `/` then skill name | Yes | **Requires manual verification** (VS Code installed, no headless skill listing). Locations depend on the selected harness/extension |
| **Gemini CLI** | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` (trusted folders only) | slash command; `gemini skills list` | Yes | **Verified** with `gemini skills list`: `~/.agents/skills` symlink, `~/.gemini/skills` symlink, project `.agents/skills` in a trusted folder. Untrusted folders skip project skills |
| **Google Antigravity** | `~/.gemini/config/skills/` (app, IDE, CLI); legacy `~/.gemini/antigravity/skills/` (IDE); CLI also `~/.gemini/antigravity-cli/skills/`, `~/.gemini/skills/` | `.agents/skills/` (legacy `.agent/skills/`) | CLI/app: `/agentic-systems-architect`; IDE: Customizations panel | Yes | CLI project path: **verified** (`agy -p` slash invocation answered from the skill; negative control without the skill failed as expected). IDE/app: **requires manual verification** |

## What the installer does

| Scope | Targets (default `auto` = those whose tool is detected) | Covers |
|---|---|---|
| Global | `claude` -> `${CLAUDE_CONFIG_DIR:-~/.claude}/skills` | Claude Code |
| Global | `agents` -> `~/.agents/skills` | Codex, Cursor, Gemini CLI, VS Code/Copilot |
| Global | `antigravity` -> `~/.gemini/config/skills` | Antigravity app, IDE, CLI |
| Global (opt-in) | `cursor`, `copilot`, `gemini`, `antigravity-legacy` | Tool-specific locations, only if you need them |
| Project | `claude` -> `.claude/skills`, `agents` -> `.agents/skills` | All of the above at project level |

- **Link mode (default):** symlinks to the canonical folder, so edits apply everywhere instantly. Symlink support is documented for Claude Code and Codex and was observed working for Gemini CLI and Antigravity CLI.
- **Copy mode (`--mode copy`):** for tools or file systems that do not follow symlinks, and for project installs you intend to commit. Copies contain a marker file so the installer can later update or remove only its own copies. Re-run `install` after updating the source.
- **Safety:** an existing entry at a target path is replaced/removed only if it is a symlink to this repository's skill or a copy carrying the marker. Anything else is reported as a conflict and left untouched. Other skills in the same directories are never touched (covered by `tests/test_install.sh`).

## Known differences and caveats

- **Duplicates:** Cursor and VS Code read both `.claude/skills` and `.agents/skills`; installing both targets may list the skill twice (same content). Install only `agents` if you do not use Claude Code.
- **Claude Code `CLAUDE_CONFIG_DIR`:** the installer follows `CLAUDE_CONFIG_DIR`. Older Claude Code versions had reports of skills not loading from a custom config dir; if the skill does not appear, also link into `~/.claude/skills` with `--targets claude` after unsetting the variable, or use a project install.
- **Gemini CLI workspace trust:** project-level skills load only in trusted folders.
- **Frontmatter extensions:** platform-specific fields (`disable-model-invocation`, `paths`, `allowed-tools`, Codex `agents/openai.yaml`) are intentionally not used, to keep one portable source. Claude.ai uploads reject non-spec keys; this skill has none.
- **Windows:** `install.sh` requires bash (WSL or Git Bash). Symlinks on Windows may need Developer Mode; use `--mode copy` otherwise.
- **Cursor documentation:** on 2026-12-01 `cursor.com/docs/context/skills` redirected to `docs.grok.com/build/agents-window/skills` ("Grok Build" branding, Cursor paths). Paths were taken from that page; re-check if Cursor's docs move again.

## Verifying discovery yourself

| Tool | Command / action |
|---|---|
| Claude Code | Ask "What skills are available?" or type `/agentic-systems-architect`; `claude plugin validate ~/.claude/skills` checks frontmatter |
| Codex | `/skills` in the CLI, or type `$` to see the skill list |
| Cursor | Type `/` in Agent chat and search for the skill |
| VS Code / Copilot | Chat: type `/`; or open the Agent Customizations / Skills view |
| Gemini CLI | `gemini skills list` (or `/skills list` in a session) |
| Antigravity | CLI: `agy -p "/agentic-systems-architect ..."`; IDE: Customizations menu in the agent side panel |
