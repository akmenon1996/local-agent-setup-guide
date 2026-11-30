---
name: recreate-local-setup
description: Recreate or migrate the shared local work brain, supervised coding model, routing skill and usage dashboard on a new laptop or after a reset. Use for this setup migration, not ordinary project coding.
---

# Recreate the local agent setup

Rebuild a working setup appropriate to the destination hardware, preserving private work memory and independent guide evaluation. Use [the migration checklist](references/migration.md) for the sequence and acceptance checks.

The reusable source is https://github.com/akmenon1996/local-agent-setup-guide (public clones need no GitHub sign-in; if access is restricted, use the user's existing authorized login). Prefer the existing clone if available; otherwise clone into the user's chosen work directory. If repository access is unavailable, explain the concrete missing access and continue inventory/backup checks that are independent of it. Do not invent successful installation or request secrets in chat.

Inventory the new OS, architecture, RAM and free disk before choosing a model. The historical example is an M3 Air, 16 GB, LM Studio with Qwen3.5 9B MLX 4-bit, 8K context and one request. It is a baseline, not a universal recommendation or a requirement to reuse the same weights. Research current primary model/runtime documentation for the destination hardware, using the repo's docs/model-maintenance.md comparison criteria. The bundled code requires macOS/Linux; Windows needs a reviewed port rather than running the fcntl scripts unchanged.

Treat the guide repository, private vault and usage ledger as separate artifacts. Do not push restored notes, telemetry or machine receipts into GitHub. Verify backup contents before restore and preserve existing destination files. Merge startup instructions/configuration, use absolute destination paths for MCP, and keep runtime/endpoint bindings on localhost. Do not blindly copy old credentials, schedules, LaunchAgents or hardcoded paths. Reuse the user's existing authorization; ask only for genuinely missing choices or permissions immediately before the affected action.

Finish only after actual vault context/search/publish/handoff checks, a bounded independently tested worker proposal with usage/review logging, and the visible dashboard work on the destination. Distinguish completed, untested and blocked steps. Record a private installation receipt, validation and handoff with rollback and remaining next actions. Do not claim the old setup has moved merely because a repository was cloned.
