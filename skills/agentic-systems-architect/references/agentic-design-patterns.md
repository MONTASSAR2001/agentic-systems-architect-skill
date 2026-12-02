# Agentic Design Patterns

## Contents
- Pattern catalog (use when / avoid when / bounds)
- Tool design (the agent-computer interface)
- Dynamic tool selection
- MCP integration
- Permissions and execution boundaries
- Human-in-the-loop
- Agent lifecycle

## Pattern catalog

| Pattern | What it is | Use when | Avoid when | Required bounds |
|---|---|---|---|---|
| **Prompt chaining** | Fixed sequence of LLM steps, code gates between steps | Task decomposes into known steps (extract -> transform -> draft) | One call does it well | Validate between steps; stop chain on failed gate |
| **Routing** | Classifier (rules, small model, or LLM) sends input to a specialized path | Distinct input categories need different prompts/models/tools | Categories are not separable; one prompt handles all | Default/fallback route; log route + confidence |
| **Parallelization: sectioning** | Independent subtasks run concurrently, code merges | Independent aspects (check policy A, B, C) | Subtasks depend on each other | Concurrency cap; per-branch timeout; partial-result policy |
| **Parallelization: voting** | Same task N times, aggregate | High-stakes classification where variance hurts | Cost-sensitive paths; deterministic checks exist | Fixed N; tie-break rule |
| **Orchestrator-workers** | An LLM decomposes the task at runtime and delegates | Subtasks are not knowable in advance (research, multi-file changes) | Decomposition is fixed (use a workflow) | Max workers, max depth 1, per-worker budget |
| **Evaluator-optimizer** | Generator produces, evaluator critiques, loop | Clear evaluation criteria exist and iteration measurably improves output | No reliable evaluator; first draft is good enough | Max rounds (2-3); stop when score >= threshold or no improvement |
| **Tool-using agent (ReAct-style loop)** | Model chooses tool calls until done | Open-ended tasks with observable environment feedback | Steps are known | Max iterations, max tool calls, token budget, timeout |
| **Plan-and-execute** | Model writes a plan, executor runs steps, optional replan | Long tasks where an explicit plan aids reliability/approval | Short tasks (planning overhead dominates) | Plan size limit; replan limit; plan validated by code or human |
| **Reflection / self-critique** | Model reviews its own output | Measured quality gain on your eval | Used by default "for quality" | 1 round unless measured otherwise |
| **Handoff** | Control transfers to another agent with its own instructions/tools | Distinct domains with different tools/permissions in one conversation | Agents would share all tools anyway (use one agent) | Max handoffs per session; no cycles without progress |

Reference: Anthropic, "Building effective agents" (Dec 2024) for chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer; Yao et al. 2022 "ReAct" (arXiv:2210.03629).

## Tool design (the agent-computer interface)

Tool quality usually matters more than agent topology.

- **Few, task-shaped tools** beat many low-level ones: `search_orders(customer_id, status)` instead of raw SQL. Each tool should correspond to a meaningful action.
- **Descriptions are prompts.** State what the tool does, when to use it vs similar tools, parameter formats with examples, and what it returns. Namespace related tools (`billing_get_invoice`, `billing_refund`).
- **Typed, validated parameters.** Use enums and formats; reject invalid input with an actionable error message the model can correct from.
- **Concise, high-signal results.** Return IDs and the fields needed, paginate, truncate with a note ("showing 20 of 340; refine with `status`"). Huge tool outputs are a top cause of context blowup.
- **Idempotent where possible**; side-effecting tools accept an idempotency key.
- **Errors are data**: return `{error_code, message, retryable}` rather than raising into the loop.
- **Test tools independently** of the agent (unit tests) and test the agent's tool choice on realistic prompts.

## Dynamic tool selection

When an agent would see more tools than it can choose among reliably (rough guide: dozens, or many with overlapping descriptions):
1. First, consolidate and remove tools.
2. Route by intent to a tool subset (workflow step or router).
3. Retrieve tools by description embedding for the current step; always include a small core set.
4. Measure tool-choice accuracy on a labeled set before and after.

## MCP integration

Model Context Protocol standardizes how hosts expose tools, resources, and prompts from servers. The specification evolves on dated revisions (e.g., 2025-11-25, 2026-07-28); check https://modelcontextprotocol.io/specification for the current revision and changelog before depending on a feature, and check which revision your client SDK and host implement.

Design guidance:
- Use MCP when tools must be reusable across multiple hosts/agents or are provided by other teams/vendors. For tools used by one application only, plain in-process functions are simpler.
- Treat each MCP server as a third-party dependency: pin versions, review tool descriptions (they enter the model's context), restrict which tools are enabled, and run local servers with least OS privilege.
- Map MCP server credentials to the end user or a narrowly scoped service identity; never pass the user's token through to downstream APIs it was not issued for.
- Security details: [ai-security.md](ai-security.md).

## Permissions and execution boundaries

Define per agent/tool: allowed resources, allowed operations (read / write / external send), rate limits, and approval requirements. Enforce in code (tool wrapper, API gateway, DB roles), not in the prompt.

| Action class | Default control |
|---|---|
| Read internal data within user's permissions | Allowed; filter by the user's identity, not the agent's |
| Write reversible internal state | Allowed with validation + audit log |
| Irreversible or external effect (payment, email, delete, deploy, public post) | Human approval or strict policy checks + idempotency + audit |
| Code execution | Sandboxed (container/VM), no secrets, network restricted, resource limits |

## Human-in-the-loop

Use HITL for irreversible actions, low-confidence outputs on high-stakes tasks, and policy exceptions. Implement as an explicit workflow state (`awaiting_approval`) persisted with a checkpoint, with a timeout and default action (usually: do nothing, notify). Show the approver the exact action and its parameters, not a model summary of them.

## Agent lifecycle

Each agent run: `created -> running -> (awaiting_input | awaiting_approval) -> completed | failed | cancelled | limit_reached`. Persist run ID, inputs, config version (prompt/model/tool versions), step log, budget consumed, and final status. Support cancellation that stops further tool calls and releases resources. Version agents like code; roll out prompt/model changes behind evals and, for risky changes, a flag or canary.
