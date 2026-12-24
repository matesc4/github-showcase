"""Negative controls use an in-memory copy of the real, successful K3s receipt."""
from copy import deepcopy
from pathlib import Path
import json
import unittest

from verify_cluster import verify

class Receipt(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.here=Path(__file__).resolve().parent
        cls.receipt=json.loads((cls.here/"receipt.json").read_text(encoding="utf-8"))

    def test_receipt_and_source_integrity(self):
        self.assertTrue(verify(self.receipt,self.here))

    def reject(self, change):
        data=deepcopy(self.receipt)
        change(data)
        with self.assertRaises((ValueError,KeyError)):
            verify(data,self.here)

    def test_refuse_missing_disposal_or_timeout(self):
        for key in ("guest_halted","ephemeral_disk_and_seed_removed","process_exited"):
            self.reject(lambda d:d.update({key:False}))
        self.reject(lambda d:d.update(timed_out=True))

    def test_refuse_different_guest_and_network(self):
        self.reject(lambda d:d.update(network_devices=1))
        self.reject(lambda d:d["observation"].update(run_id="invalid"))

    def test_refuse_invalid_controls(self):
        self.reject(lambda d:d["observation"]["policy_checks"].pop())
        self.reject(lambda d:d["observation"]["refusals"].update({"lab-check-wrong-label":0}))
        self.reject(lambda d:d["observation"]["concurrent_allow"].update({"lab-check-wrong-label":False}))

    def test_refuse_stale_repair_and_wrong_revision(self):
        self.reject(lambda d:d["observation"]["events"][3].update(rv="1"))
        self.reject(lambda d:d["observation"]["events"][3].update(revision="0"*40))
        self.reject(lambda d:d["observation"]["events"][3].update(automated=False))

    def test_refuse_different_source(self):
        self.reject(lambda d:d["sources"].update({"lab.py":"0"*64}))
        self.reject(lambda d:d["artifacts"].update({"argo.tar":"0"*64}))
        self.reject(lambda d:d["observation"]["manifest_matches"].update({"source":0}))

if __name__=="__main__":
    unittest.main()
