"""Run the real monitoring chain in a disposable Linux user session directory."""

import base64
from contextlib import contextmanager, ExitStack
import json
import os
from pathlib import Path
import secrets
import shutil
import signal
import socket
import subprocess
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import build_opener, ProxyHandler, Request

import monitor


HERE = Path(__file__).resolve().parent
HTTP = build_opener(ProxyHandler({}))
STAMP = "lab_gateway_export_timestamp_seconds"


def check(condition, message):
    if not condition:
        raise RuntimeError(message)


def wait_for(description, probe, timeout=15):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if probe():
            return
        time.sleep(0.2)
    raise TimeoutError(description)


def systemctl(*args):
    return subprocess.check_output(["systemctl", "--user", *args], text=True, timeout=15).strip()


@contextmanager
def timer(root):
    # A new name in the runtime unit search path needs no manager reload or enable.
    units = root.parent / "systemd/user"
    created = not units.exists()
    service = (HERE / "lab-gateway.service").read_text()
    check("%h/.local/share/lab-gateway" in service and "%t/lab-gateway" in service,
          "Cannot isolate the service paths")
    service = service.replace("%h/.local/share/lab-gateway", "%t/" + root.name)
    service = service.replace("%t/lab-gateway", "%t/" + root.name + "/collector")
    schedule = (HERE / "lab-gateway.timer").read_text()
    for name in ("monitor.py", "cycle.jsonl"):
        shutil.copyfile(HERE / name, root / name)
    name = root.name
    with ExitStack() as cleanup:
        if created:
            units.mkdir()
            cleanup.callback(units.rmdir)
        for suffix, body in ((".service", service), (".timer", schedule)):
            path = units / (name + suffix)
            with path.open("x") as stream:
                cleanup.callback(path.unlink)
                stream.write(body)
        cleanup.callback(systemctl, "stop", name + ".timer", name + ".service")
        systemctl("start", name + ".timer")
        yield name


@contextmanager
def server(root, command, **settings):
    log = root / (Path(command[0]).name + ".log")
    env = {"HOME": str(root), "PATH": os.defpath, "TMPDIR": str(root),
           "HTTP_PROXY": "http://127.0.0.1:1", "HTTPS_PROXY": "http://127.0.0.1:1",
           "NO_PROXY": "127.0.0.1", **settings}
    with log.open("wb") as stream:
        process = subprocess.Popen(command, cwd=root, env=env, stdout=stream, stderr=stream)
        try:
            yield process
        finally:
            if process.poll() is not None:
                raise RuntimeError(log.read_text(errors="replace")[-2000:])
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def api(url, data=None, auth=None):
    request = Request(url)
    if auth:
        request.add_header("Authorization", auth)
    if data is not None:
        request.add_header("Content-Type", "application/json")
        request.data = json.dumps(data).encode()
    try:
        with HTTP.open(request, timeout=5) as response:
            return json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"{url}: HTTP {exc.code} {exc.read()[:500]}") from exc


def ready(process, url):
    check(process.poll() is None, f"Startup failed: {url}")
    try:
        with HTTP.open(url, timeout=2) as response:
            return response.status == 200
    except (URLError, TimeoutError):
        return False


def addresses():
    with ExitStack() as stack:
        sockets = [stack.enter_context(socket.socket()) for _ in range(3)]
        for sock in sockets:
            sock.bind(("127.0.0.1", 0))
        return [f"127.0.0.1:{sock.getsockname()[1]}" for sock in sockets]


def start_stack(stack, root):
    node, prom, grafana = addresses()
    exporter = shutil.which("node_exporter") or shutil.which("prometheus-node-exporter")
    prometheus = shutil.which("prometheus")
    home = Path(os.getenv("GRAFANA_HOME", "/usr/share/grafana")).resolve()
    binary = home / "bin/grafana"
    check(exporter and prometheus and binary.is_file(), "Check PATH and GRAFANA_HOME")
    (root / "collector").mkdir()
    for folder in ("alerting", "dashboards", "datasources", "plugins"):
        (root / "provisioning" / folder).mkdir(parents=True)
    (root / "grafana.ini").touch()
    config = root / "prometheus.yml"
    config.write_text(json.dumps({"scrape_configs": [{
        "job_name": "lab", "scrape_interval": "1s", "scrape_timeout": "900ms",
        "static_configs": [{"targets": [node]}],
    }]}))
    password = secrets.token_hex(24)
    services = [
        (server(root, [exporter, "--web.listen-address=" + node, "--collector.disable-defaults",
                       "--web.disable-exporter-metrics", "--collector.textfile",
                       "--collector.textfile.directory=" + str(root / "collector")]),
         "http://" + node + "/metrics"),
        (server(root, [prometheus, "--web.listen-address=" + prom, "--config.file=" + str(config),
                       "--storage.tsdb.path=" + str(root / "tsdb")]),
         "http://" + prom + "/-/ready"),
        (server(root, [str(binary), "server", "--homepath", str(home), "--config", str(root / "grafana.ini")],
                GF_SERVER_HTTP_ADDR="127.0.0.1", GF_SERVER_HTTP_PORT=grafana.split(":")[1],
                GF_PATHS_DATA=str(root / "data"), GF_PATHS_LOGS=str(root / "logs"),
                GF_PATHS_PLUGINS=str(root / "plugins"), GF_PATHS_PROVISIONING=str(root / "provisioning"),
                GF_SECURITY_ADMIN_PASSWORD=password, GF_PLUGINS_PREINSTALL_DISABLED="true",
                GF_ANALYTICS_REPORTING_ENABLED="false", GF_ANALYTICS_CHECK_FOR_UPDATES="false",
                GF_ANALYTICS_CHECK_FOR_PLUGIN_UPDATES="false", GF_SECURITY_DISABLE_GRAVATAR="true"),
         "http://" + grafana + "/api/health"),
    ]
    processes = [(stack.enter_context(service), url) for service, url in services]
    for process, url in processes:
        wait_for(url, lambda: ready(process, url), timeout=45)
    auth = "Basic " + base64.b64encode(("admin:" + password).encode()).decode()
    return "http://" + prom, "http://" + grafana, auth


def import_dashboards(prom, grafana, auth):
    source = {"name": "Lab", "uid": "lab", "type": "prometheus", "url": prom,
              "access": "proxy", "jsonData": {"timeInterval": "1s"}}
    api(grafana + "/api/datasources", source, auth)
    dashboards = []
    for name in ("grafana.json", "grafana.de.json"):
        dashboard = json.loads((HERE / name).read_text(encoding="utf-8"))
        inputs = [dict(dashboard["__inputs"][0], value=source["uid"])]
        api(grafana + "/api/dashboards/import", {"dashboard": dashboard, "inputs": inputs}, auth)
        saved = api(grafana + "/api/dashboards/uid/" + dashboard["uid"], auth=auth)["dashboard"]
        check(saved["title"] == dashboard["title"] and len(saved["panels"]) == 3, name)
        targets = []
        for panel, original in zip(saved["panels"], dashboard["panels"]):
            target, = panel["targets"]
            check(panel["title"] == original["title"] and target["expr"] == original["targets"][0]["expr"]
                  and target["datasource"]["uid"] == source["uid"], panel["title"])
            targets.append(target)
        dashboards.append(targets)
        print(f"Imported {name} via Grafana and read back three panels", flush=True)
    return dashboards


def query(prom, expression, when):
    result = api(prom + "/api/v1/query?" + urlencode({"query": expression, "time": when}))
    series = result["data"]["result"]
    check(len(series) <= 1, expression)
    return float(series[0]["value"][1]) if series else None


def panel_values(grafana, auth, targets, when):
    queries = [dict(target, refId=key, intervalMs=1000, maxDataPoints=100)
               for key, target in zip("ABC", targets)]
    data = {"queries": queries, "from": str((when - 2) * 1000), "to": str(when * 1000)}
    results = api(grafana + "/api/ds/query", data, auth)["results"]
    values = []
    for key in "ABC":
        result = results[key]
        check(not result.get("error") and result.get("status", 200) == 200, str(result))
        samples = {}
        for frame in result["frames"]:
            columns = frame["data"]["values"]
            # Grafana can return an empty frame when the whole window lacks observations.
            if columns == []:
                continue
            stamps, points = columns
            check(len(stamps) == len(points), "Grafana column length mismatch")
            samples.update(zip(stamps, points))
        values.append(samples.get(when * 1000))
    return values


def verify(root, prom, grafana, auth, dashboards):
    directory = root / "collector"
    path = directory / "lab_gateway.prom"

    def timestamp():
        return int(next(line.split()[1] for line in path.read_text().splitlines() if line.startswith(STAMP)))

    def observe(status):
        stamp = timestamp()
        check(path.read_text() == monitor.render(status, stamp), "Unexpected collector file")
        wait_for("Prometheus scrape", lambda: query(prom, STAMP, int(time.time())) == stamp)
        check(query(prom, "node_textfile_scrape_error", int(time.time())) == 0, "Textfile collector error")
        return stamp

    def evaluate(label, when, expected):
        values = [query(prom, target["expr"], when) for target in dashboards[0]]
        check(values == expected, f"{label} Prometheus: {values} != {expected}")
        for targets in dashboards:
            values = panel_values(grafana, auth, targets, when)
            check(values == expected, f"{label} Grafana: {values} != {expected}")
        print(f"{label}: ready, observed, age = {expected} (Prometheus + Grafana EN/DE)", flush=True)

    with timer(root) as unit:
        print("Waiting for the original one-minute calendar schedule", flush=True)
        wait_for("systemd timer", path.is_file, timeout=75)
        wait_for("oneshot exit", lambda: systemctl("show", unit + ".service", "-p", "ActiveState",
                                                  "--value") == "inactive")
        check(systemctl("show", unit + ".service", "-p", "Result", "--value") == "success", "service")
        check(systemctl("show", unit + ".timer", "-p", "LastTriggerUSec", "--value"), "timer")
    cycle = monitor.read_cycle(monitor.FIXTURE)
    status = cycle[timestamp() // 60 % len(cycle)]
    stamp = observe(status)
    now = int(time.time())
    state = {503: [0, 1], None: [None, 0], 200: [1, 1]}
    evaluate("systemd timer + oneshot", now, state[status] + [now - stamp])
    for minute in (1, 2, 3):
        wait_for("next timestamp", lambda: int(time.time()) > stamp)
        subprocess.run(["/usr/bin/python3", "-B", str(root / "monitor.py"), "--minute", str(minute),
                        "--output-dir", str(directory)], check=True, timeout=10)
        stamp = observe(cycle[minute])
        now = int(time.time())
        evaluate(f"minute {minute}", now, state[cycle[minute]] + [now - stamp])
    # Prometheus evaluates at a supplied time. No clock changes or 91-second sleep.
    evaluate("at 90 seconds", stamp + 90, [1, 1, 90])
    evaluate("at 91 seconds", stamp + 91, [None, None, 91])
    monitor.publish(directory, monitor.render(200, int(time.time()) + 60))
    stamp = observe(200)
    now = int(time.time())
    evaluate("future timestamp", now, [None, None, now - stamp])


def interrupted(signum, frame):
    raise KeyboardInterrupt


if __name__ == "__main__":
    signal.signal(signal.SIGTERM, interrupted)
    runtime = Path(os.environ["XDG_RUNTIME_DIR"])
    with tempfile.TemporaryDirectory(dir=runtime, prefix="gateway-it-") as work, ExitStack() as stack:
        root = Path(work)
        prom, grafana, auth = start_stack(stack, root)
        verify(root, prom, grafana, auth, import_dashboards(prom, grafana, auth))
    print("PASS — temporary services and data removed")
