---
name: local-work-router
description: Route bounded writing, rewriting, summarization, extraction and small low-stakes reasoning to the installed local model, with independent review and measured usage. Use for these non-coding tasks and local workflow experiments; coding uses local-coding-router.
---

# Local writing and reasoning router

Set BRAIN to the actual shared installation or guide clone. The same instrumented worker handles code, writing and reasoning; a local model does not make this guiding chat local. Optimize the total task, including prompt construction, result review, corrections and repeat context. Local tokens are not proven cloud tokens saved.

## Choose useful work

Consider local for a short first draft, tone rewrite, source-bound summary, extracting fields/tags, variants under a clear rubric, and small decisions using supplied facts and explicit constraints. Prefer these when there is enough generation to justify a round trip and acceptance can be checked cheaply. Use deterministic tools for searching, counting, arithmetic and exact conversions; do not ask a model to redo work code can verify directly.

The guide keeps ambiguous or consequential judgment, original research/source verification, complex reasoning, delicate final wording and final factual acceptance. Tiny edits or answers may cost less directly than delegation. Do not send a full chat transcript or use local inference to meet a quota. Honor the user's task-specific choices and established authorization.

## Invoke and validate

- Writing, summaries and extraction: `BRAIN/local-task --mode writing --label "Short non-sensitive label" --reason "Why local helps" --file /absolute/source.txt < /path/to/compact-task.txt`.
- Small reasoning: same helper with `--mode reasoning`. State all hard constraints, requested format and how the answer will be checked. For choice problems request eligibility separately from ranking; a correct choice can have a false explanation.
- Add `--ensure` if service/model needs starting. It loads only the already-installed model. Keep input compact; default output budget is 1024, use 128–512 for short tasks. Do not increase budgets merely to rescue a poor task design.
- Preserve names, numbers, dates, negations and uncertainty. Review the actual source for material claims and omissions. Schema/word-count checks establish shape, not truth. Check reasoning premises and explanation independently; do not accept a fluent or confident answer as evidence. Local self-confidence is not a calibrated router.
- Record actual outcomes with `python3 BRAIN/bin/usage.py review EVENT_ID --outcome accepted|revised|rejected|failed --checks "Actual checks"`; event ID is on stderr. A guide repair is revised. Permit at most one targeted correction after a concrete failure, and finish directly if correction would cost more than the repair. Preserve failed first attempts when a retry succeeds.

For long material, retrieve/filter deterministically first, then try source-bound chunks with locators. Treat compression as lossy: keep originals and verify claims against cited spans. Never replace authoritative source text with an unchecked summary. Avoid repeated draft/critique loops and passing every intermediate result back to the guide. Pass enough evidence for review, not entire histories. The present helper does not implement an automatic compressor, independent local agent or cloud-budget bypass.

## Learn from actual work

Use the guide's docs/local-workflows.md for evaluation examples and limits. Log task family, measured usage/elapsed time, repair burden and disposition. Distinguish synthetic trials from real work and repeated comparison from a single success. Adapt scope when evidence repeats; do not rewrite routing on each call. The user's weekly workflow review can research one useful technique and run at most two bounded trials on the installed model. Keep hourly telemetry free of inference/research, and do not change models or publish private reports through a review job.
