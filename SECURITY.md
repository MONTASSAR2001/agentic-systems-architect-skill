# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 1.1.x | Yes |
| < 1.1 | No |

## Scope

This repository ships:

- **The skill** (`skills/agentic-systems-architect/`): Markdown instructions that AI agents load into their context. Security-relevant issues include guidance that would lead an agent to weaken security (for example, recommending disabled permission checks, unbounded execution, or unsafe handling of untrusted content), and content that could act as a prompt injection against agents using the skill.
- **The installer** (`scripts/install.sh`): writes symlinks or copies into skill directories. Security-relevant issues include writing outside the documented target paths, overwriting or deleting entries the installer does not own, or unsafe handling of paths.
- **Tests and benchmark tooling** (`tests/`): run locally by developers; issues that could execute unintended commands or leak data are in scope.

## Reporting a vulnerability

Please do not open a public issue for a vulnerability. Use GitHub's private vulnerability reporting (the **Security** tab of this repository, then **Report a vulnerability**). If that option is unavailable, open an issue asking for a private contact channel without including vulnerability details.

Include what is affected, steps to reproduce, and the potential impact. You can expect an acknowledgment within 7 days.

## Trust model for users

- A skill is followed by your AI agent with your agent's permissions. Read the skill's files before installing it, as you would review a dependency.
- Preview installer actions with `scripts/install.sh install --dry-run`.
- Pin a tagged version if you want changes to arrive only when you choose.
- No independent security audit of this project has been performed.
