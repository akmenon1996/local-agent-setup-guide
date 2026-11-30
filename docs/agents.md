# Share context across agents

## Memory through MCP

Run the brain as a stdio MCP server using an absolute clone path:

```json
{
  "mcpServers": {
    "local-second-brain": {
      "command": "/usr/bin/python3",
      "args": ["/absolute/path/local-agent-setup-guide/bin/brain.py", "mcp"]
    }
  }
}
```

This is a client-neutral configuration example; each client has its own configuration file or UI. Use its documented MCP setup. On Linux, replace `/usr/bin/python3` if necessary. With an external vault, include `SECOND_BRAIN_VAULT` in the server's environment. Agents must point at the same vault. The server itself makes no network calls; a cloud client may transmit retrieved notes to its provider.

Copy and adapt [the startup instructions](../templates/AGENTS.md.example) into a project's AGENTS.md, or your client's documented global instructions file. Replace the absolute path first. Merge with existing instructions; do not overwrite them. Shared instructions guide behavior during active work; they do not create a background process or guarantee that every client follows them.

## Routing skill

The skill lives in `skills/local-coding-router`. Set BRAIN in the skill or your startup instructions to your absolute clone path. For Codex, a project installation can be linked at `.agents/skills/local-coding-router`; the current documented user-wide skills directory is `~/.agents/skills`. Review [official skills documentation](https://learn.chatgpt.com/docs/build-skills) for your client/version. Restart or start a new chat so the installed skill can be discovered.

For another skills-capable client, install the same folder using that client's documented mechanism. This repo does not silently modify global configuration or replace existing skills.

For bounded writing, summaries, extraction and small reasoning, install the companion `skills/local-work-router` folder and see [Local workflows](local-workflows.md). All modes share instrumentation and guide review.

## Division of responsibility

| Local worker | Guide |
| --- | --- |
| Settled one-file mechanical changes | Architecture and ambiguous reasoning |
| Small functions with exact contracts | Security, concurrency and migrations |
| Predictable boilerplate or mappings | Exploration and unfamiliar APIs |
| Proposals only | Inspect, apply, independently test and accept |

Use `local-code` for every worker call to retain usage tracking. Log one meaningful guide-routing decision, not every chat response. Permit at most one targeted local correction before escalating. Do trivial edits directly when a delegation prompt and review would cost more work.
