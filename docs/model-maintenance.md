# Review local models regularly

Check weekly for credible model improvements and useful local workflow techniques. Benchmark replacement models only when there is a plausible challenger; bounded baseline workflow trials are described in [Local workflows](local-workflows.md). Repeat the hardware-fit review after changing laptops or encountering repeated local failures. Newer and higher benchmark scores do not automatically mean better accepted work on your machine.

## Weekly research

Read the latest model receipt, prior review and observed accepted/revised/rejected work first. Search dated primary model cards, release notes, publisher repositories and runtime documentation for changes since the last successful review. Firsthand reports, including accessible X posts, can reveal useful leads; verify important claims at primary sources and state when X is unavailable.

Consider at most three plausible candidates and choose at most one for a bounded evaluation. Check exact quantization/artifact size, supported runtime and prompt framing, practical context, expected total runtime memory and headroom, license, storage requirements, coding patch quality and instruction following. Distinguish download size, active parameters and total resident memory. Vendor benchmarks alone do not establish a reason to switch.

Record a dated review: baseline and exact artifact/revision; candidates and source URLs with release dates; compatibility/hardware evidence; observed local failure patterns; unknowns; disposition (keep / evaluate / switch after validation); and next review date. Store machine-specific reports in your private vault, not this guide repository. Avoid duplicate entries. Notify only for a credible challenger or a material issue requiring action.

## Fair evaluation before switching

Use the same fixed tasks, acceptance tests, relevant source context and comparable input/output budgets for baseline and challenger. Include small functions, one mechanical patch and one representative task that previously needed repair. Add independent edge cases. Do not let a model grade itself. Use a framing adapter suited to each model: the supplied helper is Qwen-specific and cannot be assumed compatible with another family.

Use the instrumented helper or a reviewed instrumented adapter. Record actual model/artifact, runtime version, context, budgets, cold/warm status, measured tokens when returned, wall time, memory pressure/peak process memory if available, pass/fail and guide repairs/review effort. Mark unmeasured fields unknown. Run one model at a time and unload between comparisons on constrained laptops. Repeat promising results rather than relying on one lucky output. Set a bounded task/run budget before benchmarking; stop on repeated failure, instability or sustained memory pressure.

A switch should improve accepted work or time to accepted result without unacceptable repair burden, memory pressure, compatibility regressions or license constraints. A lighter model may win if it preserves quality while freeing enough memory. Record the reason and tradeoffs, not a universal best-model claim. Token counts across model families do not measure equivalent work or cloud savings.

## Reversible promotion

Preserve the baseline's artifact/revision, checksum when available, runtime settings, prompt framing and evaluation results. Download/test only within the user's authorized scope and available storage; research-only monitors do not install or promote models. Test a candidate under a separate alias before changing the working local-coder alias. After measured acceptance and authorization, update the helper's model/framing if necessary, the alias, startup scripts, routing guidance and private installation receipt together. Verify an actual helper call, review logging and dashboard. Keep a documented path to restore the previous alias/settings/artifact; do not delete the only known working baseline to make room without an agreed recovery plan.

## Scheduling recipe

Create a weekly Codex heartbeat (suggested: Monday at 9 AM in the user's timezone) using [the reusable prompt](../templates/model-review-prompt.txt). Cloning this guide does not enable it. When recreating a laptop, check existing schedules before creating a duplicate and update old machine paths. Scheduled work requires the app/computer to be available. Keep this weekly research separate from the hourly usage collector, which should never run model research or load weights.
