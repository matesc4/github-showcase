# Linux monitoring · Is the gateway ready?

[Deutsch](README.de.md)

A readiness check returns HTTP 503. A minute later the monitor has no response to report. Only the first observation supports a “not ready” verdict.

**Background.** A local OpenClaw setup on Ubuntu under WSL2 used a systemd timer to record HTTP readiness, resource use and measurement gaps in JSONL. Node Exporter exposed metrics to Prometheus for a Grafana dashboard.

**Public example.** This AI-assisted reconstruction replays five fictional minutes from [cycle.jsonl](cycle.jsonl). The Python script [monitor.py](monitor.py) makes no requests and reads no host metrics. The fixture contains no operational logs. The cycle and thresholds are examples. They cannot establish uptime or explain a real incident.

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

A stopped timer can leave a readable file behind. Each export therefore carries `export_timestamp_seconds`. The dashboard in [English](grafana.json) and [German](grafana.de.json) shows its age and filters both status panels to ages between 0 and 90 seconds. Missing series also warrant checking the scrape target. The last response alone cannot distinguish a broken probe from an unreachable service.

The offline tests check the fixture, metrics and atomic file replacement. They also verify that the two dashboard files differ only in translated text and their unique IDs.

## Linux integration test

[integration.py](integration.py) requires a running systemd user session with `XDG_RUNTIME_DIR`, Python 3.9+ at `/usr/bin/python3`, and both `prometheus` and either `node_exporter` or `prometheus-node-exporter` on your `PATH`. The default Grafana location is `/usr/share/grafana`. For an unpacked distribution, set `GRAFANA_HOME` to the directory containing `bin/grafana`, `conf` and `public`.

```sh
python3 -B integration.py
```

The test starts its own instances on available ports at `127.0.0.1`. Node Exporter runs only the textfile collector. Prometheus scrapes it every second. The test copies the units under random names into the runtime directory, adjusts the two paths in the service and waits for the next minute boundary. It then stops the timer and replays minutes 1 through 3 explicitly. It requires no administrator privileges, enables no persistent units and removes its processes and files on exit.

The test imports both JSON files through the Grafana API, reads back the saved queries and compares Prometheus results and Grafana panel data against expected values. The table above describes the response cases. For a successful export, both status values remain visible at exactly 90 seconds. Both disappear at 91 seconds or if the timestamp lies in the future. The age remains visible throughout. The test sets query times and a simulated export timestamp, leaving the system clock unchanged.

Verified on Ubuntu 26.04 under WSL2 with systemd 259, Python 3.14, Node Exporter 1.10.2, Prometheus 2.53.5 and Grafana OSS 13.4.1. A successful run ends with `PASS`. Visual inspection in a browser is a separate step.

## Manual setup in a Linux lab

1. Place [monitor.py](monitor.py) and the fixture together in `~/.local/share/lab-gateway/`. Place the [service](lab-gateway.service) and [timer](lab-gateway.timer) in `~/.config/systemd/user/`.
2. Run `systemctl --user daemon-reload` and `systemctl --user start lab-gateway.timer`. Each minute the script selects the Unix minute modulo five. Missed intervals are never backfilled.
3. For a lab Node Exporter running as the same user, point `--collector.textfile.directory` at `$XDG_RUNTIME_DIR/lab-gateway`. The exporter script replaces `lab_gateway.prom` atomically. Check the directory after the first tick. Use a Prometheus scrape interval of 15 seconds and synchronized clocks.
4. Import [grafana.json](grafana.json) or [grafana.de.json](grafana.de.json) in Grafana and select the Prometheus data source. Stop the timer with `systemctl --user stop lab-gateway.timer` to watch the export age increase. Remove the demo snapshot after the experiment.
