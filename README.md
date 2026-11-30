# Local Agent Setup Guide

[Browse the wiki](https://github.com/akmenon1996/local-agent-setup-guide/wiki) for setup, laptop migration and model-review navigation.

A practical starter kit for a shared work memory, a local coding worker supervised by a stronger model, and a dashboard that measures their usage.

Extracted from a working Apple Silicon laptop setup. The scripts are deliberately small, inspectable, and use Python's standard library. Your memory stays in Markdown; the search index can be rebuilt. The worker proposes code; a separate guide reviews and tests it.

## What you get

| Component | Purpose |
| --- | --- |
| Shared brain | Sourced notes, revision-safe wiki updates, task context and handoffs |
| Local worker | Bounded coding proposals through LM Studio, with measured usage |
| Routing skill | Guidance on when delegation helps and when the guide should do the work |
| Model Desk | Local dashboard for cloud activity, local calls, and review outcomes |
| Setup recipes | Model loading, agent integration, hourly refresh and troubleshooting |

## Move to another laptop

```sh
git clone https://github.com/akmenon1996/local-agent-setup-guide.git
cd local-agent-setup-guide
```

Public access needs no sign-in; restricted access uses your existing GitHub login. Install `skills/recreate-local-setup` using your agent's documented skills mechanism and ask: **“Use $recreate-local-setup to rebuild my setup on this laptop.”** It inspects the destination hardware, follows this guide, restores private memory separately, validates the worker/dashboard and checks existing schedules. It cannot restore personal memory from this repository: bring your own verified vault backup.

## Start here

Requires macOS or Linux, Python 3.10+, and Git. The MLX example and background-service recipe target Apple Silicon macOS. Windows is not supported by these scripts (`fcntl` is used). Node 18+ is only needed for the JavaScript test.

```sh
python3 scripts/init_vault.py
./brain status
./brain context 'First project'
python3 bin/usage.py serve --port 8768
```

Open **http://127.0.0.1:8768/**. This port avoids an existing personal dashboard on 8767. An empty dashboard is expected until there are locally available Codex usage logs or helper calls. Live refresh works immediately; background scheduling is opt-in.

Then follow these in order:

1. [Choose and load a local model](docs/local-model.md).
2. [Connect agents and install routing guidance](docs/agents.md).
3. [Use the shared memory workflow](docs/memory.md).
4. [Set up usage tracking and hourly refresh](docs/usage.md).
5. [Use local writing and small reasoning](docs/local-workflows.md).
6. [Review better models regularly](docs/model-maintenance.md).
7. [Recreate this setup on another laptop](skills/recreate-local-setup/SKILL.md).
8. [Diagnose common problems](docs/troubleshooting.md).

```sh
./local-code --ensure --label 'Interval helper' < examples/coding-task.txt
# Independently inspect and test the proposal, then use the event ID printed to stderr:
python3 bin/usage.py review EVENT_ID --outcome accepted --checks 'Describe actual independent validation'
```

## How the pieces fit

```mermaid
flowchart LR
    U[User task] --> G[Guide: plan and evaluate]
    G <--> B[Shared Markdown memory]
    G -->|bounded specification| L[Local coding worker]
    L -->|proposal| G
    G --> T[Independent tests and acceptance]
    L --> D[Local usage ledger]
    C[Local Codex usage records] --> D
    D --> M[Model Desk on localhost]
```

## Honest boundaries

- A local worker does not move the guiding chat to your laptop. Anything supplied to a cloud guide still reaches that provider.
- The example Qwen3.5 9B MLX 4-bit configuration was evaluated on an M3 Air with 16 GB memory and small functions. It is not a claim about the best model for every laptop or repository-scale reliability.
- Different models tokenize differently. Local output tokens do not equal cloud tokens saved. There is no verified dollar-savings calculation.
- The collector reads local Codex session files and keeps numeric usage metadata plus model, project basename and chat identifiers. It also keeps the short labels, reasons and review checks supplied to the local helper. It does not retain prompt or generated-code text. Treat the ledger as private.
- Remote-only chats and direct LM Studio GUI usage are outside coverage. Codex log formats can change. Old-format totals are a best-effort fallback.
- This repository contains blank templates and reusable code. Your actual vault, logs, models and backups are excluded.

## Validate

```sh
python3 -m unittest discover -s tests -p 'test_*.py' -v
node tests/test_aggregate.mjs
```

Tests use temporary directories and synthetic usage records, not your real chats or local model. See [validation scope](docs/validation.md) for what this establishes.

To migrate later, install `skills/recreate-local-setup` in your agent’s documented skills directory and invoke `$recreate-local-setup`. The repository remains separate from your private memory backups.

[Official sources and example provenance](docs/sources.md) · [Contribution guidelines](CONTRIBUTING.md)
