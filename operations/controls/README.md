# Five operational checks for Windows and Linux

[Deutsch](README.de.md) · [Service monitoring](../monitoring/README.md)

How do I tell a stopped Ubuntu distribution from an inactive service? How can a restored database have the right total and still be wrong? These AI-assisted exercises draw on local OpenClaw operations on Ubuntu under WSL2. The standard tests use fictional records, temporary files and a local HTTP service.

## Standard run

Run from this directory with Python 3.11 or later and PowerShell 7 for the final two commands. No third-party packages or WSL installation are required.

```sh
python -B checks.py
python -B -m unittest -v
pwsh -NoProfile -File ./check-wsl.ps1 -Scenario Inactive
pwsh -NoProfile -File ./test-wsl.ps1
```

[Decision logic](decisions.py) · [Unit tests](test_checks.py) · [Integration tests](test_integration.py) · [PowerShell tests](test-wsl.ps1)

### 1. Ubuntu and service status

[check-wsl.ps1](check-wsl.ps1) distinguishes five scenarios. Eight further tests simulate command output for [registration, running state and systemd](wsl-status.ps1). If Ubuntu is missing, stopped or cannot be confirmed as running, the service command is skipped.

Only the following optional command reads the Windows host state. It expects a running distribution named `Ubuntu` with systemd. The example uses `cron.service`.

```powershell
pwsh -NoProfile -File ./check-wsl.ps1 -Live -Service cron.service
```

The script checks registration, then runs `wsl.exe --list --running --quiet`. It only calls `systemctl show` on a match. These are separate steps. If Ubuntu shuts down between them, the service query can restart the distribution. Use the simulation during a concurrent shutdown.

### 2. OpenClaw startup diagnosis

[startup.py](startup.py) starts an HTTP test service on an available port on `127.0.0.1`. The output shows requests received by the server. An unavailable dependency stops the check after `/dependency`. An inactive process or an unknown or mismatched configuration version stops it after `/status`. Only then does `/ready` report readiness with HTTP 200 or 503. The paths belong to the test service. The exercise requires no OpenClaw instance, Vault access or private configuration.

### 3. Four read-only MCP calls

The standard run checks the allowed fields and preassigned role. For the optional protocol test, install the Python SDK once with internet access in a separate virtual environment. The test then runs offline.

```sh
python -m pip install "mcp==1.30.0"
python -B probe_stdio.py
```

[The client](probe_stdio.py) starts [the server](mcp_probe.py) as a child process. After `initialize` and `tools/list`, it checks the responses from `status`, `diagnostics`, `history` and `report` using `tools/call`. It expects an error for `write`. The server uses a fixed role and performs no user authentication.

[Standalone MCP server with two tools](https://github.com/matesc4/read-only-mcp-server/blob/main/README.md)

### 4. Document release

[checks.py](checks.py) requires findings, a source and an explicit `approve` decision. A `hold` or incomplete input leaves no file. After approval, the exercise writes a UTF-8 report and reads it back. Existing files are never overwritten. The decision is a test input and the exercise does not verify the approver’s identity.

### 5. SQLite recovery

[The recovery exercise](checks.py) backs up a sample database, restores it into a fresh directory and reopens the destination read-only. After `PRAGMA integrity_check`, it compares individual records. At the inclusive 10:00 UTC cutoff, 50 and 50 add up to the expected total of 40 and 60. The check still flags A and B. C arrived a second later. Missing keys and `NULL` amounts count as discrepancies. Another test removes the backup before reopening the restored database.

Temporary files are removed at the end of each run. The exercise covers one SQLite database and cannot establish full system recovery.
