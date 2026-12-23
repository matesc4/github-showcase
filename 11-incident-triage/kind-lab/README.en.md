# Disposable Kubernetes readiness and rollback check

This pairs with the [fictional incident triage demo](../README.en.md). It runs a real cluster test using only a synthetic `ready\n` HTTP fixture; it is not an OpenShift deployment or a production incident.

## Observed result

[Hosted GitHub Actions run 51333254262, job 158585616980](https://github.com/matesc4/github-showcase/actions/runs/51333254262/job/158585616980) succeeded on 23 December 2026 with kind v0.33.0 and Kubernetes v1.37.0. The sanitized job log records:

| Checkpoint | Observed result | HTTP |
| --- | --- | --- |
| Baseline | 2 ready replicas, 2 ready endpoints | `ready` |
| Intentional regression | `ProgressDeadlineExceeded`; 2 original ready endpoints retained, 1 new Running but not Ready pod | `ready` |
| Workload rollback | 2 ready replicas, 2 ready endpoints, probe restored | `ready` |

Named-cluster cleanup completed. These are sampled measurements, not continuous availability or production SLA evidence.

## Run safely

Use a new GitHub-hosted Ubuntu Linux x64 Actions job (never self-hosted). Use a read-only token, do not persist checkout credentials or pass repository secrets, avoid `pull_request_target`, and set a 20-minute job timeout. Node.js 24 and Docker are needed. The script refuses non-hosted environments. See the workflow run above for the verified result and subsequent runs for later revisions. Run in the directory containing these files:

```sh
node --test test.mjs
node run.mjs
```

The first command tests pure evidence checks without a cluster. The second downloads the versioned kind binary checked against its pinned release SHA-256; kubectl v1.37.0 is checked against the checksum from the official release endpoint. It creates a randomly named disposable kind cluster, uses a dedicated kubeconfig and explicit context/namespace for every call, and only deletes that named cluster in cleanup. It does not publish ports, use the workstation context, or deploy externally. The node and synthetic BusyBox workload/client image manifests are digest-pinned. A separate client checks HTTP via the cluster-internal Service. No service-account token is mounted in the workload or the client.

## Acceptance criteria

1. Two updated/available replicas and exactly two ready EndpointSlice Pod UIDs; an in-cluster HTTP response equals `ready`.
2. Change only the workload readiness path from `/healthz` to a missing path. The Deployment's rolling update has a surge allowance of one and unavailable budget of zero. Observe current-generation `ProgressDeadlineExceeded`, a new Running but not Ready pod, and the same two old ready EndpointSlice UIDs. The HTTP check still passes.
3. Undo only the Deployment revision, not the cluster version. Observe two updated and available replicas, two ready endpoints, a restored probe and another successful HTTP check.
4. Emit only a sanitized summary of the observed counts, state, time, versions and HTTP results; no raw snapshots, UIDs, IPs, credentials or file paths. The summary is printed only if assertions and named-cluster cleanup succeed. The timed samples cannot prove uninterrupted service between observations.

## Sources and scope

- [Official kind v0.33.0 release](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) (binary and Kubernetes 1.37.0 node image); [release API with binary digest](https://api.github.com/repos/kubernetes-sigs/kind/releases/tags/v0.33.0).
- [Official Docker Hub BusyBox 1.37.0 Linux/AMD64 manifest](https://hub.docker.com/layers/library/busybox/1.37.0/images/sha256-aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a).
- [Kubernetes Deployment behavior](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/), [kubectl installation/checksum](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/).

This lab checks one controlled readiness failure and workload rollback. It is not a security certification, traffic-load test, network outage exercise, OpenShift live cluster or cluster-version downgrade.
