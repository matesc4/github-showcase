"""Run offline history, optional loopback probe or the isolated Argo CD experiment."""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time

from history import OBJECT, TARGET, encode, generate
from resources import CONTROL, NAME, SOURCE, argo, canaries, encoded, resources

DRIFT = "violet"
STAMP = r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z"


def live_object(cm, value):
    meta = cm.get("metadata", {})
    if not (cm.get("apiVersion") == "v1" and cm.get("kind") == "ConfigMap"
            and not meta.get("deletionTimestamp") and meta.get("namespace") == TARGET
            and meta.get("name") == OBJECT and cm.get("data") == {"colour": value}
            and not cm.get("binaryData")
            and re.fullmatch(r"[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}", meta.get("uid", ""))
            and re.fullmatch(r"[1-9][0-9]*", meta.get("resourceVersion", ""))):
        return None
    return {"uid": meta["uid"], "rv": meta["resourceVersion"], "value": value}


def newer(current, prior):
    # Same core/v1 ConfigMap only. Match Kubernetes' arbitrary-size decimal ordering.
    a, b = current["rv"], prior["rv"]
    return current["uid"] == prior["uid"] and (len(a), a) > (len(b), b)


def observed(app, cm, stage, prior=None):
    """Match both API objects. Reject stale, partial or manually initiated operations."""
    current = live_object(cm, stage["value"])
    if not current or (prior and not newer(current, prior)):
        return None
    status = app.get("status", {})
    sync, op = status.get("sync", {}), status.get("operationState", {})
    result = op.get("syncResult", {})
    started, finished = op.get("startedAt", ""), op.get("finishedAt", "")
    if not (sync.get("status") == "Synced" and status.get("health", {}).get("status") == "Healthy"
            and sync.get("revision") == stage["revision"] == result.get("revision")
            and op.get("phase") == "Succeeded"
            and op.get("operation", {}).get("initiatedBy", {}).get("automated") is True
            and re.fullmatch(STAMP, started) and re.fullmatch(STAMP, finished) and started <= finished
            and (not prior or started > prior["finished"])
            and any(r.get("kind") == "ConfigMap" and r.get("namespace") == TARGET
                    and r.get("name") == OBJECT and r.get("status") == "Synced"
                    for r in result.get("resources", []))):
        return None
    return {**stage, **current, "sync": "Synced", "health": "Healthy",
            "automated": True, "started": started, "finished": finished}


def until(read, seconds, clock=time.monotonic, pause=time.sleep):
    deadline = clock() + seconds
    while clock() < deadline:
        snapshot = read()
        if snapshot and clock() <= deadline:
            return snapshot
        pause(max(0, min(2, deadline - clock())))
    raise TimeoutError("Observation deadline exceeded")


def drift_patch(g2):
    return [{"op": "test", "path": "/metadata/uid", "value": g2["uid"]},
            {"op": "test", "path": "/metadata/resourceVersion", "value": g2["rv"]},
            {"op": "test", "path": "/data/colour", "value": "green"},
            {"op": "replace", "path": "/data/colour", "value": DRIFT}]


def drift_evidence(g2, response):
    injected = live_object(response, DRIFT)
    if not injected or not newer(injected, g2):
        raise ValueError("Missing or unrelated patch response")
    return {"stage": "drift", "revision": g2["revision"], **injected}


def experiment(session, root, report):
    def create(obj):
        session.kubectl(["create", "-f", "-"], encode(obj))

    def get(ns, kind, name):
        raw = session.kubectl(["get", kind, name, "-n", ns, "--ignore-not-found", "-o", "json"])
        return json.loads(raw) if raw.strip() else {}

    def patch(ns, name, operations):
        raw = session.kubectl(["patch", "configmap", name, "-n", ns, "--type=json",
                               "--patch-file=/dev/stdin", "-o", "json"], encode(operations))
        return json.loads(raw)

    def verify(expected, prior, seconds):
        return until(lambda: observed(get(CONTROL, "applications.argoproj.io", NAME),
                                      get(TARGET, "configmap", OBJECT), expected, prior), seconds)

    def ready():
        status = get(SOURCE, "pod", "git").get("status", {})
        return any(c["type"] == "Ready" and c["status"] == "True" for c in status.get("conditions", []))

    previous = None
    last_bundle = None
    for stage, bundle in generate(root, session.git):
        report["phase"] = stage["stage"]
        if previous is None:
            initial = resources(session.image, bundle)
            for obj in initial:
                create(obj)
            until(ready, 50)
            report["policy_checks"] = []
            service = get(SOURCE, "service", "git")
            source_pod = next(obj for obj in initial if obj["kind"] == "Pod")
            for name, pod in canaries(source_pod, service, stage["revision"]):
                report["phase"] = "network_" + name
                create(pod)
                meta = pod["metadata"]

                def completed():
                    status = get(meta["namespace"], "pod", meta["name"]).get("status", {})
                    if status.get("phase") == "Failed":
                        raise RuntimeError("Network check failed")
                    return status.get("phase") == "Succeeded"

                until(completed, 35)
                report["policy_checks"].append(name)
            report["phase"] = "G1"
            for obj in argo():
                create(obj)
        else:
            patch(SOURCE, "input", [
                {"op": "test", "path": "/binaryData/state.bundle", "value": encoded(last_bundle)},
                {"op": "replace", "path": "/binaryData/state.bundle", "value": encoded(bundle)},
            ])
        last_bundle = bundle
        # The kubelet projects ConfigMap changes asynchronously. No forced Argo refresh.
        previous = verify(stage, previous, 300)
        report["events"].append(previous)
        if stage["stage"] == "G2":
            report["phase"] = "drift"
            time.sleep(1.1)  # Argo operation timestamps have second precision.
            injected = drift_evidence(previous, patch(TARGET, OBJECT, drift_patch(previous)))
            report["events"].append(injected)
            report["phase"] = "selfHeal"
            # From the patch response until a new automated operation: only GET requests.
            baseline = {**previous, "rv": injected["rv"]}
            healed = verify({**stage, "stage": "selfHeal"}, baseline, 90)
            report["events"].append(healed)
            previous = healed
    report["phase"] = "cleanup"


def execute(mode, report):
    if mode == "live":
        import runner
        try:
            with runner.session(report) as session:
                if not re.fullmatch("[0-9a-f]{12}", session.run_id):
                    raise ValueError("Bad run identifier")
                with tempfile.TemporaryDirectory(dir=session.home) as root:
                    experiment(session, root, report)
                if Path(root).exists():
                    raise RuntimeError("Lab scratch remains")
        except runner.Blocked as err:
            report.update(status="blocked", reason=str(err))
            return 2
        if any(report.get(field) != "confirmed" for field in ("cluster_cleanup", "scratch_cleanup")):
            raise RuntimeError("No cluster or scratch cleanup proof")
        if report.get("policy_checks") != ["before", "wrong-label", "wrong-namespace", "after"]:
            raise RuntimeError("Missing network observations")
        if [e["stage"] for e in report["events"]] != ["G1", "G2", "drift", "selfHeal", "G3"]:
            raise RuntimeError("Incomplete observation trace")
    else:
        git = shutil.which("git")
        if not git:
            report.update(status="blocked", reason="Git required")
            return 2
        with tempfile.TemporaryDirectory() as root:
            if mode == "probe":
                from probe import probe
                report.update(probe(root, git))
            else:
                report["stages"] = [s for s, _ in generate(root, git)]
        if Path(root).exists():
            raise RuntimeError("Temporary directory remains")
        report.update(cleanup="local files removed")
    report.update(phase="done", status="passed")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["offline", "probe", "live"])
    mode = parser.parse_args().mode
    report = {"mode": mode, "phase": "preflight", "events": [], "status": "incomplete"}
    try:
        code = execute(mode, report)
    except (Exception, KeyboardInterrupt) as err:
        report["error"] = type(err).__name__  # No raw stderr, Kubernetes output or file paths.
        code = 1
    print(json.dumps(report, sort_keys=True))
    return code


if __name__ == "__main__":
    sys.exit(main())
