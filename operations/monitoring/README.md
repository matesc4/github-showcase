# Linux monitoring · Is the gateway ready?

[Deutsch](README.de.md)

A readiness check returns HTTP 503. A minute later the monitor has no response to report. Only the first observation supports a “not ready” verdict.

**Background.** A local OpenClaw setup on Ubuntu under WSL2 used a systemd timer to record HTTP readiness, resource use and measurement gaps in JSONL. Node Exporter exposed metrics to Prometheus for a Grafana dashboard.

**Public example.** This AI-assisted reconstruction replays five fictional minutes from [cycle.jsonl](cycle.jsonl). It makes no requests, reads no host metrics and includes no operational logs. The cycle and thresholds are examples. They cannot establish uptime or explain a real incident.

## Run offline

Use Python 3.9+ from this directory. The standard library is sufficient.

```sh
python -B monitor.py --minute 1
python -B monitor.py --minute 2
python -B monitor.py --minute 3
python -B -m unittest
```

The first three commands print Prometheus text. All metric names start with `lab_gateway_`.

| Minute | Simulated response | `observed` | `ready` | Next check |
| --- | --- | --- | --- | --- |
| 0 | 200 | 1 | 1 | Check the actual application response before release. |
| 1 | 503 | 1 | 0 | Inspect gateway logs and dependencies. |
| 2 | Missing | 0 | absent | Check the probe and its execution history. |
| 3–4 | 200 | 1 | 1 | Confirm recovery with another request. |

A stopped timer can leave a readable file behind. Each export therefore carries `export_timestamp_seconds`. The [dashboard](grafana.json) shows its age and filters both status panels to ages between 0 and 90 seconds. Missing series also warrant checking the scrape target. The last response alone cannot distinguish a broken probe from an unreachable service.

## Optional Linux wiring

1. Place [monitor.py](monitor.py) and the fixture together in `~/.local/share/lab-gateway/`. Place the [service](lab-gateway.service) and [timer](lab-gateway.timer) in `~/.config/systemd/user/`.
2. Run `systemctl --user daemon-reload` and `systemctl --user start lab-gateway.timer`. Each minute the script selects the Unix minute modulo five. Missed intervals are never backfilled.
3. For a lab Node Exporter running as the same user, point `--collector.textfile.directory` at `$XDG_RUNTIME_DIR/lab-gateway`. The exporter script replaces `lab_gateway.prom` atomically. Check the directory after the first tick. Use a Prometheus scrape interval of 15 seconds and synchronized clocks.
4. Import the JSON in Grafana and select the Prometheus data source. Stop the timer with `systemctl --user stop lab-gateway.timer` to watch the export age increase. Remove the demo snapshot after the experiment.

The tests cover fixture validation, metric output, file replacement and dashboard query text. Executing PromQL, importing the dashboard and running the units require a separate integration check.
