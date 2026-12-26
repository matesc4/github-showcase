# Operations in my Linux lab

[Deutsch](README.de.md) · [Back to overview](../README.md)

My local system runs Ubuntu under WSL2. These examples use fresh test data to explore operational issues I encountered. The notes distinguish the original experiments from the public reproductions. Codex and OpenClaw assisted with implementation and testing.

| Starting point | Check |
| --- | --- |
| [Linux, systemd, Prometheus and Grafana](monitoring/README.md) | How does an HTTP 503 differ from a missing observation? |
| [DNS fallback](dns/README.md) | Why does switching to a second resolver take longer when the first stays silent? |
| [Model comparison with SQLite and FastAPI](benchmark/README.md) | How can a resumed run preserve the first 101 of 160 records? |
| [Restore and cutoff](controls/README.md) | Which two incorrect records does a matching total hide? |
| [OpenClaw and service startup](controls/startup.py) | When does an active process require a configuration review? |
| [Read-only MCP queries](controls/probe_stdio.py) | Which operational data can the assigned role read? |
| [Document release](controls/README.md) | What happens when evidence for a decision is missing? |
| [Windows and WSL](controls/check-wsl.ps1) | Has Ubuntu stopped or is a single service inactive? |

[Recovery report and CSV](https://matesc4.github.io/github-showcase/operations/benchmark.html?lang=en) · [Grafana integration test](monitoring/README.md) · [MCP and WSL instructions](controls/README.md)

Run `python -B -m unittest discover -s scripts -p test_operations.py` from the repository root with Python 3.11 or later. The local FastAPI report and the MCP test need extra packages. Run the PowerShell checks and the monitoring integration test separately.
