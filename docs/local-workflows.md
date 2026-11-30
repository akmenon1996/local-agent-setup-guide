# Local writing and small reasoning

The installed model can handle more than coding. Use it for bounded first drafts, rewrites, summaries, extraction and small questions where a guide can check the answer cheaply. Preserve source facts and uncertainty; separate fluency from correctness. These are candidates for routing, not a requirement to delegate every short response.

## Use the instrumented helper

```sh
./local-task --ensure --mode writing --label 'Short source summary' --max-tokens 256 --file /absolute/source.txt < /path/to/task.txt
./local-task --mode reasoning --label 'Check a small argument' --max-tokens 256 < /path/to/reasoning-task.txt
python3 bin/usage.py review EVENT_ID --outcome accepted --checks 'Actual independent source and constraint checks'
```

`local-task` defaults to writing. `local-code` retains its existing coding default. Both use the same instrumented implementation, local model and ledger. Non-coding activity labels show `[writing]` or `[reasoning]` in Model Desk. The helper never browses, sends messages, edits source files or executes tools. Keep the model-specific prompt framing compatible when changing models.

Install `skills/local-work-router` for non-coding task selection; use `local-coding-router` for coding. Use `--ensure` only when needed. The helper's character limit is not a token guarantee, so leave context headroom. Limit output to what the acceptance check needs. Record guide-repaired output as revised, even if its style looked good.

## Practical routing

| Prefer local, with review | Prefer deterministic tools | Keep guide judgment |
| --- | --- | --- |
| Short source-bound drafts and rewrites | Search/filter before summarizing | Ambiguous or consequential decisions |
| Summaries retaining caveats and locators | Word counts, schemas and conversions | Factual/source verification |
| Field extraction with missing values explicit | Arithmetic, eligibility and sorting | Complex reasoning and final acceptance |
| A few variants or premise checks | Exact constraints and calculations | Delicate wording and original research |

Do not pre-read a whole document and reproduce it in a delegation prompt when passing an explicit relevant file suffices. Use only authorized non-sensitive sources. For long sources, retrieve relevant passages and retain source locators; chunk only when useful. A summary is lossy and can erase negations, dates or caveats. Preserve originals and inspect material claims. JSON shape checks do not establish truth.

## What the first trials showed

On November 29, 2026, the existing Qwen3.5 9B MLX 4-bit model completed six synthetic trials at a 256-token output limit. Three passed guide review unchanged: a source-bound summary, JSON extraction with a null deadline, and a missing-premise question. Three needed guide repairs: a rewrite omitted the original date; a correct option came with a false explanation; and a sensible recommendation included an unsupported contrast. One targeted correction of the option task then chose the wrong option, claiming 4 seconds was faster than 3. The loop stopped and deterministic ranking resolved it.

This small run supports supervised experiments, not a reliable success-rate estimate. It does not prove broad writing quality or token savings. See [the dated trial record](evaluations/2026-11-29-writing-reasoning.md) and [synthetic fixtures](../examples/local-task-cases.json).

## What to borrow from other implementations

- [Hazy Research's Minions](https://hazyresearch.stanford.edu/blog/2025-02-24-minions) separates local source processing from cloud coordination. Its research also describes quality/runtime tradeoffs from additional rounds. Borrow bounded decomposition and selective evidence, not its benchmark savings as a forecast for this laptop.
- [avanrossum's LM Studio skills](https://github.com/avanrossum/claude-local-llm-skills) offer concrete summarization, explanation and draft-generation routes. Their model recommendations are not evidence that the same weights fit a 16 GB laptop.
- [LocalAI-Summarizer](https://github.com/aleenabenny0/localai-summarizer) uses schema/length validation, source chunking and metadata logging, while documenting that an injected instruction can still contaminate a valid-shaped summary. Shape validation must be paired with source review.

These are sources of ideas, not dependencies installed by this guide. Targeted X searches in this review did not produce verifiable relevant posts; no X-specific claims were adopted. Recheck accessible firsthand reports in future reviews.

## Measure the complete workflow

Track task type, measured local input/output and elapsed time, acceptance, guide repair effort and retries. Delegation instructions, source review, generated text returned to the guide and a growing chat history can consume cloud input too. Prompt construction and inference are not free merely because generation is local. Prefer deterministic work and direct guide edits when they are cheaper. Use matched tasks with a recorded cloud baseline before claiming savings; this setup has not established one. Do not weaken verification to improve a savings number.

The weekly review can research one technique and run at most two bounded trials on the installed baseline when there is a useful hypothesis. Count retries within that budget. Avoid model downloads, automatic switches and endless criticism loops. Keep research/experiments separate from the inference-free hourly usage collector.
