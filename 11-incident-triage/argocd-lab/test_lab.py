"""Offline checks. All Kubernetes and Argo objects in these tests are synthetic."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import shutil
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from history import encode, generate, manifest, OBJECT, TARGET
import lab
from policy_check import advertised, denied
from resources import argo, canaries, DEST, resources, SOURCE, URL
from source import run_git

GIT = shutil.which("git")
IMAGE = "lab.invalid/python-git@sha256:" + "2"*64
REVISIONS = ["dab7ac81b0d75ba68b7da1724d8f10ac49b01915",
             "1e99aca917bde2fca60aa3db71c453539bc1db6d",
             "081719ac0226cc168517e0bf298686a6707605ac"]
SERVICE = {"spec": {"type": "ClusterIP", "clusterIP": "10.96.0.90", "selector": {"app": "lab-git"}}}
G2 = {"revision": REVISIONS[1], "value": "green", "stage": "G2"}


def config(value="green", rv="20"):
    cm = manifest(value)
    cm["metadata"].update(uid="00000000-0000-0000-0000-000000000001", resourceVersion=rv)
    return cm


def application(oid=REVISIONS[1], tick=2):
    stamp = f"2025-01-01T00:00:0{tick}Z"
    return {"status": {
        "sync": {"status": "Synced", "revision": oid}, "health": {"status": "Healthy"},
        "operationState": {
            "startedAt": stamp, "finishedAt": stamp, "phase": "Succeeded",
            "operation": {"initiatedBy": {"automated": True}},
            "syncResult": {"revision": oid, "resources": [
                {"kind": "ConfigMap", "namespace": TARGET, "name": OBJECT, "status": "Synced"}]},
        },
    }}


class GitAndManifests(unittest.TestCase):
    def test_isolated_real_history_no_user_identity_or_hooks(self):
        self.assertIsNotNone(GIT, "This suite requires Git")
        with tempfile.TemporaryDirectory() as root:
            with patch.dict(os.environ, {"GIT_DIR": "must-not-be-used", "GIT_AUTHOR_NAME": "wrong",
                                         "GIT_CONFIG_COUNT": "1", "GIT_CONFIG_KEY_0": "bad"}):
                stages = [stage for stage, _ in generate(root, GIT)]
            self.assertEqual([s["revision"] for s in stages], REVISIONS)
            self.assertEqual(stages[0]["tree"], stages[2]["tree"])
            self.assertNotEqual(stages[0]["tree"], stages[1]["tree"])
            repo = Path(root) / "state.git"
            self.assertEqual(run_git(GIT, repo, ["remote"]), b"")
            self.assertEqual(run_git(GIT, repo, ["log", "--format=%an %ae %cn %ce"]).splitlines(),
                             [b"GitOps Lab lab@example.invalid GitOps Lab lab@example.invalid"]*3)
            self.assertFalse((repo / "hooks").exists())
            for stage in stages:
                content = run_git(GIT, repo, ["show", stage["revision"] + ":config/banner.json"])
                self.assertEqual(content, encode(manifest(stage["value"])))
        self.assertFalse(Path(root).exists())

    def test_single_source_destination_and_type(self):
        project, app = [obj["spec"] for obj in argo()]
        self.assertEqual(project["sourceRepos"], [URL])
        self.assertEqual(project["destinations"], [DEST])
        self.assertEqual(project["namespaceResourceWhitelist"], [{"group": "", "kind": "ConfigMap"}])
        self.assertEqual(project["clusterResourceBlacklist"], [{"group": "*", "kind": "*"}])
        self.assertEqual(app["destination"], DEST)
        self.assertEqual(app["source"]["repoURL"], URL)
        self.assertEqual(app["source"]["targetRevision"], "main")
        self.assertEqual(app["syncPolicy"]["automated"], {"selfHeal": True, "prune": False})

    def test_pod_never_pulls_no_token_no_host_path(self):
        with self.assertRaises(ValueError):
            resources("lab:latest", b"")
        objects = {o["kind"]: o for o in resources(IMAGE, b"fixture")}
        pod = objects["Pod"]["spec"]
        self.assertFalse(pod["automountServiceAccountToken"])
        self.assertTrue(all("hostPath" not in v for v in pod["volumes"]))
        container = pod["containers"][0]
        self.assertEqual(container["imagePullPolicy"], "Never")
        self.assertTrue(container["securityContext"]["readOnlyRootFilesystem"])
        self.assertEqual(objects["Service"]["spec"]["type"], "ClusterIP")
        self.assertEqual(objects["NetworkPolicy"]["spec"]["egress"], [])


class Policy(unittest.TestCase):
    def test_namespace_label_controls_and_readiness_gate(self):
        pod = resources(IMAGE, b"fixture")[-1]
        cases = list(canaries(pod, SERVICE, REVISIONS[0]))
        self.assertEqual([name for name, _ in cases], ["before", "wrong-label", "wrong-namespace", "after"])
        self.assertEqual([item["metadata"]["namespace"] for _, item in cases],
                         ["argocd", "argocd", TARGET, "argocd"])
        self.assertEqual([item["metadata"]["labels"]["app.kubernetes.io/name"] for _, item in cases],
                         ["argocd-repo-server", "lab-other", "argocd-repo-server", "argocd-repo-server"])
        for (_, item), result in zip(cases, ("allow", "deny", "deny", "allow")):
            spec = item["spec"]
            self.assertTrue(spec["readinessGates"])
            self.assertNotIn("volumes", spec)
            self.assertFalse(spec["automountServiceAccountToken"])
            self.assertEqual(spec["containers"][0]["command"][-3:], ["10.96.0.90", REVISIONS[0], result])
        for bad in ("127.0.0.1", "localhost", "None"):
            with self.assertRaises(ValueError):
                list(canaries(pod, {"spec": {**SERVICE["spec"], "clusterIP": bad}}, REVISIONS[0]))

    def test_only_two_tcp_timeouts_pass_denial(self):
        with patch("policy_check.socket.socket") as sock:
            connect = sock.return_value.__enter__.return_value.connect
            with self.assertRaises(RuntimeError):
                denied("10.96.0.90")
            connect.side_effect = ConnectionRefusedError
            with self.assertRaises(ConnectionRefusedError):
                denied("10.96.0.90")
            connect.reset_mock()
            connect.side_effect = TimeoutError
            denied("10.96.0.90")
            self.assertEqual(connect.call_count, 2)

    def test_unrelated_advertisement_fails(self):
        with patch("policy_check.http.client.HTTPConnection") as http:
            response = http.return_value.getresponse.return_value
            response.status = 200
            response.getheader.return_value = "application/x-git-upload-pack-advertisement"
            response.read.return_value = b"001e# service=git-upload-pack\n0000" + REVISIONS[1].encode() + b" refs/heads/main"
            with self.assertRaises(RuntimeError):
                advertised("10.96.0.90", REVISIONS[0])


class Observations(unittest.TestCase):
    def test_wrong_revision_despite_healthy(self):
        self.assertIsNone(lab.observed(application(REVISIONS[0]), config(), G2))
        app = application()
        app["status"]["operationState"]["syncResult"]["revision"] = REVISIONS[0]
        self.assertIsNone(lab.observed(app, config(), G2))

    def test_manual_sync_wrong_resource_and_unhealthy(self):
        for key, value in (("operation", {}), ("phase", "Running"), ("syncResult", {})):
            app = application()
            app["status"]["operationState"][key] = value
            self.assertIsNone(lab.observed(app, config(), G2))
        app = application()
        app["status"]["health"]["status"] = "Progressing"
        self.assertIsNone(lab.observed(app, config(), G2))

    def test_patch_response_required(self):
        g2 = lab.observed(application(), config(), G2)
        for obj in ({}, config(), config("violet"), config("green", "21")):
            with self.assertRaises(ValueError):
                lab.drift_evidence(g2, obj)
        self.assertEqual(lab.drift_evidence(g2, config("violet", "21"))["rv"], "21")

    def test_bad_repair_stale_operation_and_recreated_object(self):
        baseline = {**lab.observed(application(), config(), G2), "rv": "21"}
        self.assertIsNone(lab.observed(application(), config("green", "22"), G2, baseline))
        healed = application(tick=3)
        self.assertIsNone(lab.observed(healed, config("violet", "22"), G2, baseline))
        self.assertIsNone(lab.observed(healed, config("green", "21"), G2, baseline))
        replaced = config("green", "22")
        replaced["metadata"]["uid"] = "00000000-0000-0000-0000-000000000002"
        self.assertIsNone(lab.observed(healed, replaced, G2, baseline))
        self.assertEqual(lab.observed(healed, config("green", "22"), G2, baseline)["rv"], "22")

    def test_stale_resource_version_rejected_even_with_fresh_controller(self):
        g2 = lab.observed(application(), config(), G2)
        with self.assertRaises(ValueError):
            lab.drift_evidence(g2, config("violet", "19"))
        baseline = {**g2, "rv": "21"}
        for rv in ("19", "20", "21", "0", "022", "nan"):
            self.assertIsNone(lab.observed(application(tick=3), config("green", rv), G2, baseline))
        self.assertTrue(lab.observed(application(tick=3), config("green", "1" + "0"*50), G2, baseline))

    def test_timeout_and_late_success(self):
        ticks = [0]
        def pause(seconds):
            ticks[0] += seconds
        with self.assertRaises(TimeoutError):
            lab.until(lambda: None, 3, lambda: ticks[0], pause)
        self.assertEqual(ticks[0], 3)
        with self.assertRaises(TimeoutError):
            lab.until(lambda: pause(5) or True, 2, lambda: ticks[0], pause)


class SimulatedCluster:
    git, image, run_id, home = GIT, IMAGE, "0"*12, None

    def __init__(self):
        self.writes = []
        self.stage = 0

    def kubectl(self, args, stdin=None):
        if args[0] == "create":
            self.writes.append(json.loads(stdin)["kind"])
            return b""
        if args[0] == "patch":
            operations = json.loads(stdin)
            self.writes.append(args[2])
            self.stage += 1
            if args[2] == OBJECT:
                assert self.stage == 2 and operations == lab.drift_patch({"uid": config()["metadata"]["uid"],
                                                                         "rv": "20"})
                return encode(config("violet", "21"))
            assert SOURCE in args and operations[0]["path"] == "/binaryData/state.bundle"
            return b"{}"
        assert args[0] == "get"
        if args[1] == "service":
            return encode(SERVICE)
        if args[1] == "pod" and args[2].startswith("lab-check-"):
            return encode({"status": {"phase": "Succeeded"}})
        if args[1] == "pod":
            return encode({"status": {"conditions": [{"type": "Ready", "status": "True"}]}})
        if args[1] == "configmap":
            return encode([config("blue", "10"), config(), config("green", "22"),
                           config("blue", "30")][self.stage])
        return encode(application(REVISIONS[[0, 1, 1, 2][self.stage]], self.stage + 1))


class Flow(unittest.TestCase):
    def test_synthetic_cluster_real_git_no_write_to_heal(self):
        api = SimulatedCluster()
        report = {"events": []}
        with tempfile.TemporaryDirectory() as root, patch("lab.time.sleep"):
            lab.experiment(api, root, report)
        self.assertEqual(api.writes, ["Namespace", "Namespace", "NetworkPolicy", "ConfigMap",
                                      "Service", "Pod", *["Pod"]*4, "AppProject", "Application", "input", OBJECT, "input"])
        self.assertEqual([e["stage"] for e in report["events"]], ["G1", "G2", "drift", "selfHeal", "G3"])
        self.assertEqual([e["revision"] for e in report["events"]],
                         [REVISIONS[i] for i in [0, 1, 1, 1, 2]])

    def test_live_entry_requires_both_cleanup_confirmations(self):
        for cluster, scratch in (("confirmed", "unconfirmed"), ("unconfirmed", "confirmed")):
            @contextmanager
            def session(report):
                yield SimulatedCluster()
                report.update(cluster_cleanup=cluster, scratch_cleanup=scratch)
            fake = SimpleNamespace(session=session, Blocked=LookupError)
            with patch.dict(sys.modules, runner=fake), patch("lab.experiment"):
                with self.assertRaisesRegex(RuntimeError, "cleanup proof"):
                    lab.execute("live", {"events": []})

    def test_bad_network_stops_before_application(self):
        class Failing(SimulatedCluster):
            def kubectl(self, args, stdin=None):
                if args[:3] == ["get", "pod", "lab-check-wrong-label"]:
                    return encode({"status": {"phase": "Failed"}})
                return super().kubectl(args, stdin)
        api = Failing()
        report = {"events": []}
        with tempfile.TemporaryDirectory() as root, self.assertRaises(RuntimeError):
            lab.experiment(api, root, report)
        self.assertNotIn("AppProject", api.writes)
        self.assertEqual(report["policy_checks"], ["before"])

    def test_blocked_before_mutation(self):
        class Blocked(Exception):
            pass
        def block(report):
            raise Blocked("No isolation")
        report = {}
        with patch.dict(sys.modules, runner=SimpleNamespace(session=block, Blocked=Blocked)), \
                patch("lab.experiment") as run:
            self.assertEqual(lab.execute("live", report), 2)
            run.assert_not_called()
            self.assertEqual(report["status"], "blocked")

    def test_failure_always_exits_session_and_failed_cleanup_never_passes(self):
        for failed_cleanup in (True, False):
            exits = []
            @contextmanager
            def session(report):
                try:
                    with tempfile.TemporaryDirectory() as tmp:
                        instance = SimulatedCluster()
                        instance.home = tmp
                        yield instance
                finally:
                    exits.append(True)
                    report["cluster_cleanup"] = "unconfirmed" if failed_cleanup else "confirmed"
                    if failed_cleanup:
                        raise RuntimeError("No cleanup proof")
            report = {"events": []}
            fake = SimpleNamespace(session=session, Blocked=LookupError)
            with patch.dict(sys.modules, runner=fake), patch("lab.experiment", side_effect=TimeoutError):
                with self.assertRaises(RuntimeError if failed_cleanup else TimeoutError):
                    lab.execute("live", report)
            self.assertEqual(exits, [True])
            self.assertEqual(report["cluster_cleanup"], "unconfirmed" if failed_cleanup else "confirmed")


if __name__ == "__main__":
    unittest.main()
