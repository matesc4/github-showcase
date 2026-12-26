"""Decisions shared by the independent, local exercises. No I/O."""

FIELDS = {"status": "ready", "diagnostics": "last_check", "history": "samples",
          "report": "summary"}


def compare_inventory(expected, actual):
    """A missing row and a NULL amount are both discrepancies, even on both sides."""
    return sorted(key for key in expected.keys() | actual.keys()
                  if expected.get(key) is None or actual.get(key) is None
                  or expected[key] != actual[key])


def readiness(service, dependency, expected_version, observed_version):
    if dependency is not True:
        return "wait_for_dependency"
    if service != "active":
        return "check_startup"
    if (type(expected_version) is not int or type(observed_version) is not int
            or observed_version != expected_version):
        return "review_config"
    return "probe_service"


def query(profile, tool, snapshot):
    """The host supplies the role. A tool call cannot select one."""
    if profile != "operator" or tool not in FIELDS:
        raise PermissionError("not allowed")
    field = FIELDS[tool]
    return {field: snapshot[field]}


def review(sections):
    missing = [key for key in ("findings", "source", "decision")
               if not isinstance(sections.get(key), str) or not sections[key].strip()]
    approved = not missing and sections["decision"] == "approve"
    return {"export_allowed": approved, "missing": missing}
