---
name: local-coding-router
description: Route coding implementation between the installed local Qwen worker and the guiding model, minimizing total cloud tokens and review work. Use when implementing, fixing, refactoring, or generating code across this user's projects; also use for local-model routing and usage review.
---

# Local coding router

The user wants local implementation with a stronger guide/evaluator across sessions. Optimize accepted, tested work per cloud token, including the cost of delegation and repair. Local output is not proof of cloud-token savings.

Set BRAIN to the absolute path of your clone of local-agent-setup-guide. Use that clone's local-code helper. See docs/agents.md before enabling this skill. The example worker is Qwen3.5 9B MLX 4-bit with an 8192-token context and one request at a time on Apple Silicon. This configuration is a tested example, not a universal model recommendation.

## Choose the route

**Use local** when the design is already settled, relevant source is available, the task has a crisp acceptance check, and the expected code volume justifies a round trip: one-file mechanical changes, adapters/mappings, boilerplate, tightly specified small functions, predictable tests, or behavior-preserving refactors with a fixed design. Start with one file; include a second only when tightly coupled and the complete contract remains compact.

**Use the guide** for architecture, repository exploration, ambiguous bugs, unfamiliar APIs requiring research, security/auth/concurrency/data-migration logic, broad integration, final acceptance, and work where local review/repair costs more than direct implementation. Also handle tiny edits directly when delegation instructions would cost more tokens than the change. For bounded non-coding drafts, summaries, extraction and small reasoning, use the local-work-router skill. Document/research tools and tiny replies do not need local inference just to satisfy a quota.

The user's current request takes priority. Honor a request for local-only processing; explain the boundary if cloud evaluation is also requested. Do not claim this chat itself runs locally.

## Delegate efficiently

1. Reuse the current plan and targeted context; do not scan the entire repo or read full files solely to feed the worker. Give the minimum source needed, exact requested behavior, constraints, and expected output format. Use a compact task file or stdin, excluding credentials and unrelated conversation.
2. Invoke `BRAIN/local-code --ensure --label "Short non-sensitive task label" --reason "Why local is appropriate" --file /absolute/source.py < /path/to/task.txt`. Omit --file for a self-contained task. Default output budget is 1024 tokens; raise --max-tokens only for necessary code. Keep input below the helper's 22,000-character limit and prefer substantially less. Do not send an entire chat transcript.
3. The helper starts/reloads the existing local model when necessary, logs measured usage and elapsed time, and returns a proposal. It does not execute commands or edit source files. It uses direct-answer prompt framing because the runtime ignores this artifact's reasoning toggle. Do not replace it with untracked ad hoc HTTP calls.
4. Read the actual output. Validate patch scope, inspect logic and edge cases, apply only justified changes, and run appropriate independent tests. Do not trust a claim that tests ran. Record the result with `python3 BRAIN/bin/usage.py review EVENT_ID --outcome accepted --checks "What was checked"`. Use revised when the guide repairs it, rejected when discarded, failed when unusable. The event ID is printed to stderr. Review outcome should describe the final disposition of that local proposal.
5. Permit at most one targeted local correction after a concrete failure. If it repeats, drifts, times out, or needs broad reasoning, stop the loop and finish with the guide. Do not download another model, disable resource guardrails, or extend budgets indefinitely to rescue delegation.

Log one guide-routing rationale per substantive task or milestone with `python3 BRAIN/bin/usage.py decision cloud --reason "Concise reason"`; batch it with an already-needed tool call. Do not add logging calls for every reply. Codex cloud usage is collected automatically from locally stored usage records, so do not invent manual token counts.

## Keep tracking useful

Local usage is recorded automatically for helper calls across working directories. Non-sensitive labels and reasons only; the ledger stores no prompts, generated code, or conversation text. Thread attribution uses CODEX_THREAD_ID / CODEX_SESSION_ID when available.

The dashboard is at `http://127.0.0.1:8768`. `python3 BRAIN/bin/usage.py refresh` rebuilds its snapshot without calling any model. Any scheduler you explicitly install and live refresh must not load the coding model or perform research. Model-loading and failed calls are not successful delegations. Historical setup evaluations are labeled separately.

Use observed accepted/revised/rejected outcomes to adjust task scope. Keep routing changes evidence-based: do not rewrite this skill hourly or generalize one failure into a universal rule. Record a durable finding and propose a narrow change when repeated results justify it. Save project decisions and handoffs in the second brain as usual.

## Periodic model review

Follow BRAIN/docs/model-maintenance.md for weekly research and evidence before switching. Hourly telemetry never performs model research. A new release is a candidate; require a fair independent comparison, practical hardware fit and a rollback plan before promotion. For a new laptop or reset, use recreate-local-setup and reassess hardware.
