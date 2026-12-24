"""Exercise the actual error-path cleanup without changing any backend or router."""
import argparse
import json
from contextlib import ExitStack
from unittest.mock import patch

import run


class SimulatedCloseError(OSError):
    """A synthetic supervisor error after every real channel has closed."""


def fail_on_close():
    raise SimulatedCloseError


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", required=True, action="store_true")
    parser.parse_args()
    # Spawned children import their own unpatched module. Only the parent's
    # preflight read fails, after both processes have already been started.
    with patch.object(run, "read_frame", side_effect=EOFError):
        evidence = run.execute()
    cleanup = evidence["cleanup"]
    ok = (not evidence["passed"] and evidence.get("error") == "EOFError"
          and "injection_ns" not in evidence["events"]
          and set(cleanup["exit_codes"]) == {"primary", "standby"}
          and cleanup["all_started_processes_exited"])
    stack = ExitStack()
    stack.callback(fail_on_close)  # Registered first, called last.
    with patch.object(run, "ExitStack", return_value=stack):
        late = run.execute()
    late_cleanup = late["cleanup"]
    late_ok = (not late["passed"] and late.get("error") == "SimulatedCloseError"
               and late.get("metrics", {}).get("total_samples") == run.ATTEMPTS
               and set(late_cleanup["exit_codes"]) == {"primary", "standby", "router", "probe"}
               and late_cleanup["all_started_processes_exited"])
    print(json.dumps({"check": "preflight_error_cleanup", "passed": ok,
                      "observed_error": evidence.get("error"), "cleanup": cleanup,
                      "late_error": {"passed": late_ok, "run_passed": late["passed"],
                                     "observed_error": late.get("error"),
                                     "cleanup": late_cleanup}}, indent=2))
    raise SystemExit(0 if ok and late_ok else 1)
