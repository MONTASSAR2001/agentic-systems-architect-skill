# Source Register

All sources accessed on **2026-12-01**. "Method" says how the content was checked: **fetched** = the page itself was retrieved and read; **search** = confirmed via search-result summaries of official pages (lower confidence); **prior** = established knowledge (papers, long-standing docs) not re-fetched this session.

## Agent Skills format and platforms

| Source | Method | Decisions supported |
|---|---|---|
| https://agentskills.io/specification | fetched | Frontmatter fields and limits (name <= 64, description <= 1024, compatibility <= 500, metadata string map), name == directory, progressive disclosure (< 5000 tokens, < 500 lines), references one level deep, `skills-ref validate` |
| https://code.claude.com/docs/en/skills | fetched | Claude Code locations (personal, project, nested, plugin, enterprise), frontmatter extensions, `/name` invocation, 1,536-char listing cap, live reload, `claude plugin validate`, reserved folder names `synced`/`anthropic-skills`, symlinked skill entries |
| https://code.claude.com/docs/en/claude-directory (via search) | search | `CLAUDE_CONFIG_DIR` relocates `~/.claude` paths; installer honors it |
| https://learn.chatgpt.com/docs/build-skills (redirect from developers.openai.com/codex/skills) | fetched | Codex locations `.agents/skills` (CWD to repo root), `~/.agents/skills`, `/etc/codex/skills`; `$skill` / `/skills`; symlinks followed; skill-list context budget |
| https://docs.grok.com/build/agents-window/skills (redirect from cursor.com/docs/context/skills) | fetched | Cursor locations `.agents/skills`, `.cursor/skills`, `~/.agents/skills`, `~/.cursor/skills`, compatibility reads of `.claude`/`.codex`; `/` invocation |
| https://code.visualstudio.com/docs/copilot/customization/agent-skills | fetched | VS Code: `/` invocation, `user-invocable`, `disable-model-invocation`, three-level loading |
| https://docs.github.com/en/copilot/concepts/agents/about-agent-skills (via search) | search | Copilot locations `.github/skills`, `.claude/skills`, `.agents/skills`, `~/.copilot/skills`, `~/.agents/skills` |
| https://antigravity.google/docs/skills | fetched | Antigravity locations: `.agents/skills` (legacy `.agent/skills`), `~/.gemini/config/skills`, legacy `~/.gemini/antigravity/skills` (IDE), CLI-only paths |
| https://geminicli.com/docs/cli/skills/ (via search) | search | Gemini CLI `~/.gemini/skills` / `~/.agents/skills` alias, workspace `.gemini/skills` / `.agents/skills`; `gemini skills list` (confirmed locally) |

## Architecture, agents, RAG

| Source | Method | Decisions supported |
|---|---|---|
| Anthropic, "Building effective agents" (Dec 2024) https://www.anthropic.com/engineering/building-effective-agents | prior | Workflows vs agents; chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer; start simple |
| https://www.anthropic.com/engineering/multi-agent-research-system | fetched | ~4x (agents) / ~15x (multi-agent) token use vs chat; 90.2% gain on internal research eval; poor fits (shared context, dependencies, most coding) |
| https://www.anthropic.com/news/contextual-retrieval | fetched | 35% / 49% / 67% top-20 retrieval-failure reductions; skip RAG for knowledge bases under ~200k tokens |
| https://microsoft.github.io/graphrag/ | fetched | GraphRAG indexing (TextUnits, extraction, Leiden clustering, community summaries); Local/Global/DRIFT/Basic query modes |
| Edge et al. 2024, arXiv:2404.16130 (GraphRAG) | prior | Community-summary global retrieval |
| Guo et al. 2024, arXiv:2410.05779 (LightRAG); Gutiérrez et al. 2024, arXiv:2405.14831 (HippoRAG) | prior | Lighter graph-augmented retrieval alternatives |
| Asai et al. 2023, arXiv:2310.11511 (Self-RAG); Yan et al. 2024, arXiv:2401.15884 (CRAG); Jeong et al. 2024, arXiv:2403.14403 (Adaptive-RAG) | prior | Agentic RAG building blocks |
| Yao et al. 2022, arXiv:2210.03629 (ReAct) | prior | Tool-using agent loop |
| Cormack et al. 2009 (Reciprocal Rank Fusion, SIGIR) | prior | RRF with k = 60 |
| Liu et al. 2023, arXiv:2307.03172 (Lost in the Middle) | prior | Context ordering |
| Gao et al. 2022, arXiv:2212.10496 (HyDE); Khattab & Zaharia 2020, arXiv:2004.12832 (ColBERT) | prior | Query transformation; late interaction |
| Es et al. 2023, arXiv:2309.15217 (RAGAS) | prior | RAG metrics framing |

## Frameworks and protocols

| Source | Method | Decisions supported |
|---|---|---|
| https://docs.langchain.com/oss/python/releases/langchain-v1 and .../langgraph-v1 (via search) | search | LangChain 1.0 `create_agent` (middleware); LangGraph v1 (Oct 2025) durable execution, checkpointers, interrupts; `create_react_agent` deprecated |
| https://github.com/microsoft/autogen ; https://learn.microsoft.com/agent-framework/migration-guide/from-autogen (via search) | search | AutoGen in maintenance mode; Microsoft Agent Framework as successor (1.0 GA reported April 2026 - third-party date, verify) |
| https://openai.github.io/openai-agents-python/ (via search) | search | Agents SDK: handoffs, guardrails, sessions, tracing (exported to OpenAI by default) |
| https://docs.crewai.com/en/introduction (via search) | search | CrewAI Crews vs Flows |
| https://modelcontextprotocol.io/specification/2026-07-28/changelog (via search) | search | MCP 2026-07-28: stateless protocol layer, Tasks, authorization hardening, deprecation of Roots/Sampling/Logging |
| PydanticAI, LlamaIndex Workflows, Haystack 2.x, DSPy, Claude Agent SDK, Google ADK, Temporal, DBOS | prior | Framework characterizations kept generic; the skill instructs agents to verify current APIs before use |

## Security and observability

| Source | Method | Decisions supported |
|---|---|---|
| https://genai.owasp.org/llm-top-10/ | fetched | OWASP Top 10 for LLM Applications 2025 (LLM01-LLM10) |
| Simon Willison, "The lethal trifecta for AI agents" (June 2025) https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/ | prior | Private data + untrusted content + external communication |
| Debenedetti et al. 2025, arXiv:2503.18813 (CaMeL) | prior | Control/data-flow separation against injection |
| MCP security best practices (modelcontextprotocol.io) | prior | Token passthrough discouraged; confused deputy; server vetting |
| https://opentelemetry.io/docs/specs/semconv/gen-ai/ (via search) | search | GenAI semantic conventions still "Development"; reorganized in 2026 - the skill tells agents to check the current spec |

## Re-verification policy

Re-check rows marked **search** or **prior** before relying on version-specific claims, and refresh this register whenever `references/framework-selection.md`, `references/agentic-design-patterns.md` (MCP), `references/observability.md` (OTel), or `docs/COMPATIBILITY.md` change.
