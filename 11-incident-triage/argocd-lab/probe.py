"""Optional, real local Git read test. No cluster, external traffic or push."""
from http.client import HTTPConnection
from pathlib import Path
from threading import Thread

from history import encode, generate, manifest
from policy_check import advertised
from source import Source, run_git


def probe(root, git):
    bundle = Path(root) / "state.bundle"
    client = Path(root) / "client.git"
    client.mkdir()
    run_git(git, client, ["init", "--bare", "--template=", "--initial-branch=main",
                          "--object-format=sha1"])
    stages = []
    with Source(("127.0.0.1", 0), git, bundle) as server:
        worker = Thread(target=server.serve_forever, kwargs={"poll_interval": .05}, daemon=True)
        worker.start()
        try:
            url = f"http://127.0.0.1:{server.server_port}/state.git"
            for stage, contents in generate(root, git):
                bundle.write_bytes(contents)
                advertised("127.0.0.1", stage["revision"], server.server_port)
                run_git(git, client, ["-c", "http.followRedirects=false", "-c", "credential.helper=",
                                      "fetch", "--no-tags", "--no-recurse-submodules", url,
                                      "refs/heads/main"], extra={"GIT_ALLOW_PROTOCOL": "http"})
                if (run_git(git, client, ["rev-parse", "FETCH_HEAD"]).decode().strip() != stage["revision"]
                        or run_git(git, client, ["show", "FETCH_HEAD:config/banner.json"])
                        != encode(manifest(stage["value"]))):
                    raise ValueError("Remote state mismatch")
                stages.append(stage)
            for verb, path in (("GET", "/state.git/info/refs?service=git-receive-pack"),
                               ("POST", "/state.git/git-receive-pack"),
                               ("GET", "/state.git/config")):
                conn = HTTPConnection("127.0.0.1", server.server_port, timeout=4)
                try:
                    conn.request(verb, path)
                    if conn.getresponse().status != 403:
                        raise ValueError("Forbidden route accepted")
                finally:
                    conn.close()
        finally:
            server.shutdown()
            worker.join(timeout=3)
            if worker.is_alive():
                raise RuntimeError("HTTP thread still running")
    return {"stages": stages, "forbidden_routes": 3, "listener_closed": True}
