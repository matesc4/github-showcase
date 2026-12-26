[Deutsch](README.md) · **English** · [All demos](../README.md)

# Incident triage lab

**[Open the Kubernetes experiment with kind](kind-lab/README.en.md)** · When the new pod failed readiness, both original endpoints remained ready. The test compared pod UIDs, rolled back to the captured Deployment revision and checked HTTP again. Three samples cannot establish continuous availability.

This experiment runs without a GitOps controller. In a separate K3s experiment, Argo CD corrected a manual change at the same commit. A new commit then restored the original desired value. On a single host, process failover lost one of 32 requests in each of ten runs.

[Open the offline demonstration](index.html?lang=en) · [GitOps with Argo CD](argocd-lab/README.en.md) · [Measure failover](failover-lab/README.en.md) · [View recorded results](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=en)

A Kubernetes-style status label says something useful, but not necessarily what happened. Six entirely fictional scenarios illustrate how an operator can separate a symptom from a supported finding. Choose a case, inspect the observation list and compare the tempting shortcut with the conservative conclusion and a proposed read-only follow-up.

| Scenario | What the reader should learn |
|---|---|
| Repeated restarts | CrashLoopBackOff alone is not an explanation. The recent termination record supports a reported OOM kill, not the cause of memory pressure. |
| [Rollout stalls](kind-lab/README.en.md) | Running is not Ready; a failed readiness probe is not evidence of a restart. |
| Name not found | The specific Service lookup failed, while a control name resolved. A cluster-wide DNS outage is not established. |
| Request denied | A matching authorization denial is evidence of denied access, not an unreachable API. |
| Old failure | Discard an old observation and a fresh observation for another resource. Keep the cause unresolved. |
| Conflicting views | Contradictory observations for the same target require reconciliation. |

## Two test paths

The [Pages workflow](../.github/workflows/pages.yml) runs at least 44 offline tests through the [verification script](../scripts/test_incident_labs.py). The minimum counts are 28 for Argo CD, 6 for K3s evidence and 10 for failover. The separate [CI workflow](../.github/workflows/ci.yml) tests the demo and also starts a disposable Kubernetes cluster for readiness and rollback. [Run 27](https://github.com/matesc4/github-showcase/actions/runs/51946094602) records that experiment.

## Run and test

Extract the showcase ZIP and open the demo page in a modern browser. It works offline and does not request permissions or connect to a real cluster.

From this directory, with Node.js 22+:

~~~sh
node --test test.mjs
~~~

Tests use Node's built-in runner and execute the same JavaScript from the HTML page, including each language in a minimal DOM simulation. No npm dependencies.

## What is and is not demonstrated

The evidence items are manually constructed and use fictional scope identifiers rather than a real Kubernetes object UID. The rule set uses an illustrative five-minute freshness window and exact equality on structured fields. Real incident triage needs workload identity, telemetry provenance, collection times, authorization, scope-specific freshness expectations, and a broader diagnostic process. An actual OOM reason might be only one of several observations needed.

The simulator doesn't access any cluster, invoke tools, provide automated remediation, evaluate an LLM or measure production performance. It intentionally refuses a definite finding when evidence conflicts or more than one exercise rule matches. It is an educational example, not a production decision engine.

Background references (official Kubernetes documentation): [Pod lifecycle](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/), [probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/), [DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/), [authorization](https://kubernetes.io/docs/reference/access-authn-authz/authorization/). All exercise content and code were written independently.

[English showcase overview](../README.md) · [Deutsch](README.md)
