# Operational checks on Windows and Linux

[Deutsch](README.de.md) · [Service monitoring](../monitoring/README.md)

A running process, a readable backup and a complete report each need a different check. These AI-assisted exercises use fictional data. They read no host state or private files.

Run from this directory with Python 3.11 or later and PowerShell 7 for the last two commands.

```sh
python -B checks.py
python -B -m unittest -v
pwsh -NoProfile -File ./check-wsl.ps1 -Scenario Inactive
pwsh -NoProfile -File ./test-wsl.ps1
```

| Task | Decision in the exercise |
|---|---|
| Windows and WSL2 | Skip the service check when Ubuntu is stopped. An inactive service in a running distribution calls for a different diagnosis. All five scenarios run without starting WSL. |
| OpenClaw and its dependencies | Check the dependency, process and configuration version before probing readiness. Version drift returns `review_config`. |
| Backup and recovery | A temporary SQLite copy passes the integrity check. At the 10:00 UTC cutoff, inclusive, 50 and 50 add up to the same total as the expected 40 and 60. Comparing individual records flags A and B. Order C arrived later and is excluded. |
| Monitoring via MCP | A preassigned role can read individual fields for status, diagnostics, history and reporting. The check rejects other roles and write tools. |
| Document release | Hold the export if the findings, source or decision are missing. The test also covers blank fields. |

**Local context.** Running OpenClaw on Ubuntu under WSL2 involved startup checks, renewing Vault access and monitoring configuration drift. Four read-only MCP tools provided access to operational data. A separate document workflow stopped before export when a required section was missing.

[Python example](checks.py) · [Tests](test_checks.py) · [PowerShell](check-wsl.ps1) · [Standalone MCP server with two tools](https://github.com/matesc4/read-only-mcp-server/blob/main/README.md)

The exercise checks decisions. It runs no Vault or MCP transport, authenticates no users and produces no documents. The copy check cannot establish full system recovery.
