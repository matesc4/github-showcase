"""No engine, cluster or external commands. Failed assumptions must stop the guest."""
import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock

import runner as r


def inventory():
    return {"version": 1, "boot_id": "test-boot", "disposable": True, "exclusive": True,
            "offline": True, "policy_enforced": True, "disk_cap_gib": 24, "destroy_at_uptime_s": 1800,
            "sha256": {n: "a"*64 for n in ("docker", "git", "argo.tar", "redis.tar", "source.tar")},
            "images": {k: v+"@sha256:"+"b"*64 for k, v in r.IMAGES.items()}}


class GuestTest(unittest.TestCase):
    def setUp(self):
        self.home = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.images = inventory()["images"]
        self.guest = r.Guest(self.home, self.images)

    def test_windows_and_wsl_do_not_start_commands(self):
        with patch.object(r.subprocess, "run") as child:
            for system, release in (("Windows", "11"), ("Linux", "6.6-microsoft-standard-WSL2")):
                report = {}
                with patch.object(r.platform, "system", return_value=system), \
                     patch.object(r.platform, "machine", return_value="x86_64"), \
                     patch.object(r.platform, "release", return_value=release), \
                     self.assertRaises(r.Blocked), r.session(report):
                    self.fail("unexpected guest")
                self.assertEqual(report, {"cluster_cleanup": "not_started"})
            child.assert_not_called()

    def test_guest_is_single_use_even_with_current_ticket(self):
        with patch.object(r, "ONCE", self.home/"once"):
            r.claim()
            with self.assertRaises(r.Blocked):
                r.claim()

    def test_ticket_rejects_stale_boot_untrusted_assets_and_interfaces(self):
        args = ["test-boot", 15, {"lo", "labkind0"}, 2, 4*2**20]
        r.validate(inventory(), *args)
        for i, bad in enumerate(["stale", 120, {"lo", "eth0"}, 64, 16*2**20]):
            with self.assertRaises(r.Blocked):
                r.validate(inventory(), *args[:i], bad, *args[i+1:])
        for key in ("exclusive", "disposable", "offline", "policy_enforced"):
            with self.assertRaises(r.Blocked):
                r.validate({**inventory(), key: False}, *args)
        for ref in ("test:latest", "elsewhere.invalid/source@sha256:" + "c"*64):
            data = inventory()
            data["images"]["source"] = ref
            with self.assertRaises(r.Blocked):
                r.validate(data, *args)

    def test_digest_required_before_any_transformation(self):
        artifact = self.home/"fixture"
        artifact.write_bytes(b"fixture")
        with patch.object(r, "trusted"):
            r.checked(artifact, hashlib.sha256(b"fixture").hexdigest())
            with self.assertRaises(r.Blocked):
                r.checked(artifact, "c"*64)
        with self.assertRaises(r.Blocked):
            r.manifest(b"unapproved", self.images)

    def test_manifest_known_layout_only(self):
        part = f"        image: {r.ARGO}:v3.6.7\n        imagePullPolicy: Always\n"
        data = (part*5 + f"        image: {r.REDIS}:8.10.1-alpine\n").encode()
        with patch.object(r, "CORE", hashlib.sha256(data).hexdigest()):
            output = r.manifest(data, self.images)
        self.assertEqual(output.count(b"imagePullPolicy: Never"), 6)
        self.assertEqual(output.count(b"@sha256:"), 6)
        other = data + b"        image: surprise:latest\n"
        with patch.object(r, "CORE", hashlib.sha256(other).hexdigest()), self.assertRaises(r.Blocked):
            r.manifest(other, self.images)

    def test_explicit_context_and_child_environment(self):
        with patch.dict(r.os.environ, {"KUBECONFIG": "foreign", "HTTPS_PROXY": "foreign"}), \
             patch.object(r.subprocess, "run", return_value=Mock(stdout=b"ok")) as child:
            self.assertEqual(self.guest.kubectl(["create", "-f", "-"], b"body"), b"ok")
            cmd, env = child.call_args.args[0], child.call_args.kwargs["env"]
            self.assertEqual(cmd[1:5], ["--kubeconfig", self.guest.config, "--context", self.guest.context])
            self.assertEqual(env["KUBECONFIG"], self.guest.config)
            self.assertNotIn("HTTPS_PROXY", env)
            self.assertLessEqual(child.call_args.kwargs["timeout"], 110)
            for args in (["get", "--context=foreign"], ["delete", "namespace"], ["get", "--raw=/"]):
                with self.assertRaises(ValueError):
                    self.guest.kubectl(args)
            child.assert_called_once()

    def test_occupied_engine_is_never_reused(self):
        with patch.object(self.guest, "run", return_value=b"other") as call, self.assertRaises(r.Blocked):
            self.guest.prepare()
        call.assert_called_once_with("docker", "ps", "-aq")

    def test_api_must_be_local_even_after_create(self):
        for endpoint in (b"https://other.invalid:6443", b"https://127.0.0.1:99999"):
            with patch.object(self.guest, "owned", return_value=True), \
                 patch.object(self.guest, "run", side_effect=[b"", endpoint]) as call, \
                 self.assertRaisesRegex(RuntimeError, "endpoint"):
                self.guest.start()
            self.assertEqual(call.call_count, 2)

    def test_no_cluster_delete_if_name_or_image_mismatch(self):
        self.guest.node_id = "ours"
        for answers in ([b"other"], [self.guest.node.encode(), b"other"]):
            with patch.object(self.guest, "run", side_effect=answers) as call, \
                 self.assertRaisesRegex(RuntimeError, "Ownership"):
                self.guest.finish()
            self.assertTrue(all(c.args[0] == "docker" for c in call.call_args_list))

    def test_delete_is_scoped_and_residue_fails(self):
        for residue in (b"", b"remaining"):
            answers = [b"", b"", residue, b"", b'[{"Containers":{}}]']
            with patch.object(self.guest, "owned", side_effect=[True, False]), \
                 patch.object(self.guest, "run", side_effect=answers) as call:
                if residue:
                    with self.assertRaises(RuntimeError):
                        self.guest.finish()
                else:
                    self.guest.finish()
                self.assertEqual(call.call_args_list[0].args, ("kind", "delete", "cluster", "--name",
                                  self.guest.name, "--kubeconfig", self.guest.config))

    def test_start_or_observation_failure_still_cleans_up(self):
        for phase in ("prepare", "start", "experiment", "finish", "normal"):
            guest, report = Mock(run_id="abcdef012345"), {}
            if phase in ("prepare", "start", "finish"):
                getattr(guest, phase).side_effect = RuntimeError(phase)
            real_scratch = tempfile.TemporaryDirectory
            with patch.object(r, "preflight", return_value=self.images), \
                 patch.object(r, "claim"), \
                 patch.object(r, "Guest", return_value=guest), \
                 patch.object(r.tempfile, "TemporaryDirectory", side_effect=lambda **kw: real_scratch()):
                try:
                    with r.session(report):
                        if phase == "experiment":
                            raise RuntimeError(phase)
                    self.assertEqual(phase, "normal")
                except RuntimeError as err:
                    self.assertEqual(str(err), phase)
            self.assertEqual(guest.finish.call_count, int(phase != "prepare"))
            expected = {"prepare": "not_started", "finish": "unconfirmed"}.get(phase, "confirmed")
            self.assertEqual(report["cluster_cleanup"], expected)
            self.assertEqual(report["scratch_cleanup"], "confirmed")
            self.assertEqual(report["vm_disposal"], "external_confirmation_required")


if __name__ == "__main__":
    unittest.main()
