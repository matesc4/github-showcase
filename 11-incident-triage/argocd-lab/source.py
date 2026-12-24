"""Read-only smart HTTP for a tiny Git bundle. No receive-pack, shell or user config."""
import ipaddress
import os
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

REFS = "/state.git/info/refs?service=git-upload-pack"
PACK = "/state.git/git-upload-pack"
MAX = 65536


def clean_env(home):
    env = {k: os.environ[k] for k in ("SYSTEMROOT", "WINDIR") if k in os.environ}
    env.update({
        "PATH": os.defpath, "HOME": str(home), "XDG_CONFIG_HOME": str(home),
        "TMPDIR": str(home), "TMP": str(home), "TEMP": str(home),
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
        "GIT_ATTR_NOSYSTEM": "1", "GIT_TERMINAL_PROMPT": "0",
        "GIT_ALLOW_PROTOCOL": "file", "GIT_CEILING_DIRECTORIES": str(home),
        "LC_ALL": "C",
    })
    return env


def run_git(git, directory, args, data=b"", extra=None):
    env = clean_env(directory)
    if extra:
        env.update(extra)
    result = subprocess.run(
        [str(git), "-c", "core.hooksPath=" + os.devnull, "-c", "gc.auto=0",
         "-c", "commit.gpgSign=false", *args],
        cwd=directory, env=env, input=data, capture_output=True, timeout=8, check=True,
    )
    return result.stdout


def reply(git, bundle, path, body):
    # Kubernetes projects the whole bundle atomically. Take one snapshot per request.
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        with bundle.open("rb") as f:
            data = f.read(MAX + 1)
        if not data or len(data) > MAX:
            raise ValueError("Invalid bundle size")
        (work / "state.bundle").write_bytes(data)
        run_git(git, work, ["clone", "--bare", "--template=", "-b", "main",
                            "state.bundle", "state.git"])
        # Smart HTTP v0. Ignore the optional protocol-v2 negotiation header.
        cmd = ["upload-pack", "--stateless-rpc"]
        if path == REFS:
            advertisement = run_git(git, work, [*cmd, "--advertise-refs", "state.git"])
            return ("application/x-git-upload-pack-advertisement",
                    b"001e# service=git-upload-pack\n0000" + advertisement)
        if path != PACK:
            raise ValueError("Invalid route")
        return "application/x-git-upload-pack-result", run_git(git, work, [*cmd, "state.git"], body)


class ReadOnly(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # No requests, filesystem paths or backend output in evidence.

    def do_GET(self):
        if self.path != REFS:
            return self.send_error(403)
        self.answer(b"")

    def do_POST(self):
        if self.path != PACK:
            return self.send_error(403)
        size = self.headers.get("Content-Length", "")
        if (self.headers.get("Transfer-Encoding") or not size.isascii() or not size.isdigit()
                or len(size) > 5 or not 0 < int(size) <= MAX
                or self.headers.get("Content-Type") != "application/x-git-upload-pack-request"):
            return self.send_error(400)
        body = self.rfile.read(int(size))
        if len(body) != int(size):
            return self.send_error(400)
        self.answer(body)

    def answer(self, body):
        try:
            content_type, payload = reply(self.server.git, self.server.bundle, self.path, body)
        except (ValueError, OSError, subprocess.SubprocessError):
            return self.send_error(503)
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)


class Source(HTTPServer):
    def __init__(self, address, git, bundle):
        self.git, self.bundle = git, bundle
        super().__init__(address, ReadOnly)

    def get_request(self):
        conn, address = super().get_request()
        conn.settimeout(4)
        return conn, address

    def handle_error(self, request, client_address):
        pass  # A disconnected client must not leak a traceback.


if __name__ == "__main__":
    if (os.name != "posix" or os.geteuid() != 10001 or Path(__file__) != Path("/input/source.py")
            or not Path("/input/state.bundle").is_file() or "POD_IP" not in os.environ):
        raise SystemExit("Internal lab Pod entry point only")
    ip = ipaddress.IPv4Address(os.environ["POD_IP"])
    if not any(ip in ipaddress.ip_network(net) for net in
               ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16")):
        raise SystemExit("Private IPv4 Pod IP required")
    with Source((str(ip), 8080), "/usr/bin/git", Path("/input/state.bundle")) as server:
        server.serve_forever()
