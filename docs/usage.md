# Model Desk and hourly refresh

Start with `python3 bin/usage.py serve --port 8768`, then open http://127.0.0.1:8768/. Keep that process running for foreground use. This does not alter another service on 8767.

The browser refreshes every 30 seconds. Each API refresh scans changed local Codex session files. No inference is needed to collect usage. The dashboard displays guide output, uncached/cached input, local output, review outcomes, routing decisions and a recent-activity table.

## Storage and scope

Defaults:

- macOS: `~/Library/Application Support/Local Agent Setup/state/usage.sqlite3`
- Linux: `~/.local/state/local-agent-setup/state/usage.sqlite3`
- Override the base directory with `SECOND_BRAIN_USAGE_HOME`.
- Override the Codex log root with `CODEX_HOME` (default `~/.codex`).
- `SECOND_BRAIN_TIMEZONE` controls displayed times (default UTC; use an IANA name).

The snapshot is `data.json` beside `state/`. These files are local/private and excluded from this repository. Labels, reasons, review notes, model names, project basenames and chat identifiers remain metadata worth protecting. Do not publish the ledger or expose the server to a network. Host and Origin checks are retained, and the server binds only to 127.0.0.1. Other local processes can still access it.

The collector deduplicates response records and falls back to cumulative deltas for old logs. The old format is an approximation, especially for inherited baselines and unusual resets. Locally retained logs are the coverage boundary, not all account usage. Primary assistant, subagent and automatic review overhead are separate. Direct LM Studio GUI calls are not captured. Tokenizer differences prevent treating local output as cloud tokens saved; subscription cost is not derivable from this ledger.

## Review local work

After actual independent checks, use the event ID from the helper's stderr:

```sh
python3 bin/usage.py review EVENT_ID --outcome revised --checks 'Fixed a null-input bug; independent edge-case tests passed'
python3 bin/usage.py decision cloud --reason 'Architecture and independent acceptance require guide judgment'
python3 bin/usage.py refresh
```

Keep review checks brief and non-sensitive. Never mark a proposal accepted merely because it generated successfully.

## Optional macOS background service

Generate two LaunchAgent definitions and a minimal runtime copy with:

```sh
python3 scripts/prepare_macos_dashboard.py
```

This only prepares files and prints the installation commands. It does not start services or modify global agent instructions. The server starts at login after installation; the collector job runs hourly without a model. Choose a free port with `--port`. Sleeping or logged-out computers delay background work.

macOS can block a background process from reading code in Documents. The script places a small runtime under Application Support, with state outside the clone. Rerun it after dashboard/collector changes, and restart the installed server to pick up Python changes. Keep helper calls and the installed collector on the same `SECOND_BRAIN_USAGE_HOME`, `CODEX_HOME` and timezone configuration. This preparation script uses defaults; edit the generated environment if overriding them.

On Linux, run the foreground server under a service manager you administer. An hourly timer can call the absolute `bin/usage.py refresh` path with the same environment; no Linux service installer is bundled. Codex users can alternatively create an hourly automation running that refresh command, keeping quiet on success and notifying on failure. Merely cloning this repo creates no schedule.
