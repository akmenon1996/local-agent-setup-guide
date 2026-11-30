# Troubleshooting

| Symptom | Check or repair |
| --- | --- |
| Dashboard refuses connection | Confirm the server process is running, the chosen port is free, and the browser uses the same port. Test `/health`. A static HTML file cannot load the usage API. |
| Background service fails from Documents | Use the Application Support runtime recipe. Do not disable macOS protections or grant broad file access just to serve these files. |
| Dashboard is empty | Confirm local Codex session files exist under CODEX_HOME. New installs have no local helper history. Direct LM Studio GUI calls do not appear. |
| Local server/model not found | Open LM Studio, run `lms ls`, verify the downloaded key and `local-coder` alias, and check port 1234. `--ensure` cannot download weights. |
| Long thinking with no answer | The supplied helper's direct-answer framing is specific to the evaluated Qwen artifact. Check framing/runtime compatibility before increasing output budgets. |
| Truncated proposal | Reduce scope or source context. Treat a length-limited response as incomplete and independently check the final code. |
| High memory pressure | Stop concurrent model work, reduce context/task size or unload an idle model. Do not disable runtime guardrails or delete source folders. |
| Wiki revision conflict | Read the current page, merge changes and publish with its new revision. |
| New skill does not appear | Confirm the directory for your client/version and open a new chat. Check the skill's clone path. |
| App signature fails after runtime initialization | Use a normal official reinstall and verify the application again. Do not strip signatures or bypass Gatekeeper. |

Cache cleanup is optional and separate from installation. Inspect actual space usage first and use each tool's documented cache cleanup. Do not automatically delete developer folders, models, browser profiles, credentials or backups. Available disk storage and available RAM are different constraints.
