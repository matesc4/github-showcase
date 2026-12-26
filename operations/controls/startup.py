"""An OpenClaw startup exercise using a disposable HTTP stand-in on loopback."""
from contextlib import contextmanager
from dataclasses import dataclass
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from threading import Thread

from decisions import readiness


@dataclass(frozen=True)
class Scenario:
    dependency: bool = True
    process: str = "active"
    version: int | None = 2
    ready: bool = True


@contextmanager
def local_gateway(scenario):
    requests = []

    class Handler(BaseHTTPRequestHandler):
        timeout = 2

        def do_GET(self):
            requests.append(self.path)
            routes = {
                "/dependency": (200 if scenario.dependency else 503, {}),
                "/status": (200, {"process": scenario.process, "version": scenario.version}),
                "/ready": (200 if scenario.ready else 503, {"ready": scenario.ready}),
            }
            code, payload = routes.get(self.path, (404, {}))
            body = json.dumps(payload).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    with HTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        try:
            yield server.server_port, requests
        finally:
            server.shutdown()
            thread.join()


def _read(port, path):
    # No proxy, redirects, external URL or credentials.
    client = HTTPConnection("127.0.0.1", port, timeout=2)
    try:
        client.request("GET", path)
        response = client.getresponse()
        return response.status, json.loads(response.read())
    finally:
        client.close()


def diagnose(scenario, expected_version=2):
    with local_gateway(scenario) as (port, requests):
        dependency, _ = _read(port, "/dependency")
        status = {}
        if dependency == 200:
            _, status = _read(port, "/status")
        result = readiness(status.get("process"), dependency == 200,
                           expected_version, status.get("version"))
        if result == "probe_service":
            code, body = _read(port, "/ready")
            result = "ready" if code == 200 and body.get("ready") is True else "not_ready"
    return {"result": result, "requests": requests}
