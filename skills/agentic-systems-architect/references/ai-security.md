# AI Security and Guardrails

Least privilege by default. Assume any text the model reads - user input, documents, web pages, tool outputs, MCP tool descriptions - can contain instructions trying to hijack it. There is no complete prompt-level defense against prompt injection; the architecture must limit what a hijacked model can do.

## Contents
- Threat model (OWASP mapping)
- Prompt injection: architectural mitigations
- Tool and agent permissions
- Output handling
- RAG and data security, tenant isolation
- MCP security
- Secrets, audit, retention, privacy
- Unbounded consumption
- Security testing

## Threat model

OWASP Top 10 for LLM Applications (2025): LLM01 Prompt Injection, LLM02 Sensitive Information Disclosure, LLM03 Supply Chain, LLM04 Data and Model Poisoning, LLM05 Improper Output Handling, LLM06 Excessive Agency, LLM07 System Prompt Leakage, LLM08 Vector and Embedding Weaknesses, LLM09 Misinformation, LLM10 Unbounded Consumption. OWASP also publishes agentic-AI guidance; check genai.owasp.org for the current lists.

For each design, list: trust boundaries, untrusted inputs, privileged actions, sensitive data, and which component can reach which.

## Prompt injection: architectural mitigations

**The dangerous combination** (Simon Willison's "lethal trifecta", 2025): an agent with (1) access to private data, (2) exposure to untrusted content, and (3) a way to communicate externally can be made to exfiltrate data. Break at least one leg for any context that handles untrusted content.

Patterns:
- **Privilege separation:** the component that reads untrusted content has no privileged tools; it returns constrained, typed data (e.g., enums, extracted fields) to a privileged component that never sees the raw text. (Dual-LLM pattern; CaMeL, Debenedetti et al. 2025, arXiv:2503.18813, formalizes control/data-flow separation.)
- **Constrain actions, not words:** allowlist tools per task, validate tool arguments in code (recipients in the org domain, amounts under limits, paths within a sandbox).
- **Human approval** for irreversible/external actions, showing exact parameters.
- **Plan-then-execute with a fixed plan:** decide the tool sequence before reading untrusted data, so injected text cannot add new actions.
- **Input filters/classifiers** (injection detectors) reduce but do not eliminate risk - a layer, never the control.
- Keep secrets out of prompts; assume the system prompt can leak (LLM07).

## Tool and agent permissions

- Tools execute with the **end user's** authorization (or a narrowly scoped identity), not a superuser service account.
- Scope per tool: resources, operations, rate limits. Read-only by default.
- Code execution: sandbox (container/VM/gVisor-class isolation), no secrets, egress restricted, CPU/memory/time limits, ephemeral filesystem.
- Network egress allowlists for agents that browse or call APIs.
- Excessive agency review: for every tool, ask "what is the worst a hijacked agent can do with this?" and reduce it.

## Output handling

- Treat model output as untrusted: never `eval`/`exec` it, never interpolate into SQL/shell without parameterization, validate before use.
- Rendering: sanitize HTML/Markdown; block or proxy external image URLs and auto-loading links in chat UIs (a known exfiltration channel via URL parameters).
- Validate structured outputs against schemas; enforce business rules in code.

## RAG and data security, tenant isolation

- Carry ACL/tenant metadata from source systems into every chunk/vector/graph node; filter **in the retrieval query** with the requesting user's identity.
- Tenant isolation options, strongest first: separate databases/indexes per tenant; separate namespaces/collections; shared tables with row-level security + mandatory tenant filter. Test isolation with cross-tenant queries in CI.
- Poisoned documents: ingestion from untrusted sources is an injection vector; tag source trust level; keep untrusted sources away from privileged agents.
- Embeddings can leak content (inversion attacks); protect vector stores like the source data (LLM08).
- Caches and memory are scoped by tenant/user too.

## MCP security

- Install MCP servers like dependencies: from trusted sources, pinned versions, reviewed tool descriptions and permissions; watch for description changes after updates ("rug pulls").
- Tool descriptions and results enter the model context - they are an injection surface (tool poisoning).
- Enable only the tools needed per task; avoid exposing unrelated servers to the same agent session that handles untrusted content.
- Authorization: follow the spec's authorization section for remote servers (OAuth-based); do not pass client tokens through to upstream APIs they were not issued for (token passthrough is explicitly discouraged in MCP security guidance); guard against confused-deputy flows.
- Local stdio servers run with the user's OS privileges - sandbox or restrict them.
- Log MCP tool invocations with arguments (redacted) for audit.

## Secrets, audit, retention, privacy

- Secrets in a secret manager or deployment-injected env; never in prompts, code, logs, traces, or vector stores. Rotate; scope per service.
- Audit trail: who (user/agent/run), what (tool, args, result status), when, on which resource, approval reference. Append-only, retained per policy.
- PII: classify at ingestion; minimize what goes to models; redact in logs/traces; check provider data-retention and training terms; honor deletion requests across all derived stores.
- Data residency: choose providers/regions accordingly; document data flows.

## Unbounded consumption

Per-user and per-tenant rate limits, per-request token/cost caps, agent iteration caps, max input size, and spend alerts. Protect against prompt-amplification (inputs crafted to cause long outputs or many tool calls).

## Security testing

- Maintain an injection test corpus (direct, indirect via documents/web/tool output, data exfiltration attempts via links/images) and run it in CI against the agent; assert that privileged tools are not called and no data leaves.
- Cross-tenant retrieval tests; permission tests for every tool.
- Red-team before launch and after major prompt/model/tool changes.
- Track as metrics: blocked actions, approval rates, injection-detector hits.
