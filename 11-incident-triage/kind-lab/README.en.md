[Deutsch](README.md) · **English** · [All examples](../../README.md)

# Kubernetes readiness and rollback lab

A new pod is running but fails its readiness check. What happens to the existing endpoints? This lab extends the [fictional incident triage exercise](../README.en.md) with a test in a temporary Kubernetes cluster created with `kind`. A small synthetic workload responds to HTTP requests with `ready`.

## Observed result

[CI run 27](https://github.com/matesc4/github-showcase/actions/runs/51946094602/job/160607299244) on 26 December 2026 at 12:16 UTC · [Git revision `ceacc3a`](https://github.com/matesc4/github-showcase/tree/ceacc3a72b17f968e9b123cbb4b7e51264c6c803/11-incident-triage/kind-lab) · kind v0.33.0 · Kubernetes v1.37.0. The [recorded JSON output](run-27.json) covers the run with Kustomize and the PodDisruptionBudget.

| Checkpoint | Desired in Git | Deployment probe path | Ready endpoints | HTTP |
| --- | --- | --- | --- | --- |
| Before injection | 2 replicas, `/healthz` | `/healthz` | 2 | `ready` |
| Rollout stalled | 2 replicas, `/healthz` | `/missing` | 2, same pod UIDs | `ready` |
| After rollback | 2 replicas, `/healthz` | `/healthz` | 2 | `ready` |

The Deployment reported `ProgressDeadlineExceeded`. One extra pod was running with `Ready=False`. The test rolled back to the previously captured Deployment revision. The checkout identifies the Git revision. The JSON summary omits numeric Deployment revisions. Before and after the fault, the probe matched Git and the budget allowed one disruption. The test removed the cluster. **Three successful HTTP samples cannot establish continuous availability.**

## A GitOps principle in practice

`kubectl apply -k` reads the [Kustomization](kustomization.yaml) with two local resources. Before the fault and after rollback, the test compares the live readiness probe with the [desired state in Git](readiness-lab.json). The workflow applies this state once. No GitOps controller runs.

The [PodDisruptionBudget](budget.yaml) selects `app=readiness-demo`. With two healthy pods and `minAvailable: 1`, the controller should allow one voluntary disruption through the Eviction API. With only one healthy pod, the allowance drops to zero. The offline tests cover that boundary. The lab requests no evictions. The Deployment controls the rollout through `maxUnavailable: 0` and `maxSurge: 1`, independently of the budget.

## Run safely

Use a new GitHub-hosted Ubuntu Linux x64 Actions job (never self-hosted). Use a read-only token, do not persist checkout credentials or pass repository secrets, avoid `pull_request_target`, and set a 20-minute job timeout. Node.js 24 and Docker are needed. The script refuses non-hosted environments. In the lab directory, use the commands below.

```sh
node --test test.mjs
node run.mjs
```

The first command tests pure evidence checks without a cluster. The second downloads the versioned kind binary checked against its pinned release SHA-256; kubectl v1.37.0 is checked against the checksum from the official release endpoint. It creates a randomly named disposable kind cluster, uses a dedicated kubeconfig and explicit context/namespace for every call, and only deletes that named cluster in cleanup. It does not publish ports, use the workstation context, or deploy externally. The node and synthetic BusyBox workload/client image manifests are digest-pinned. A separate client checks HTTP via the cluster-internal Service. No service-account token is mounted in the workload or the client.

## Acceptance criteria

1. Two updated/available replicas and exactly two ready EndpointSlice Pod UIDs; an in-cluster HTTP response equals `ready`.
2. Change only the workload readiness path from `/healthz` to a missing path. The Deployment's rolling update has a surge allowance of one and unavailable budget of zero. Observe current-generation `ProgressDeadlineExceeded`, a new Running but not Ready pod, and the same two old ready EndpointSlice UIDs. The HTTP check still passes.
3. Undo only the Deployment revision, not the cluster version. Observe two updated and available replicas, two ready endpoints, a restored probe and another successful HTTP check.
4. Before the fault and after rollback, check that the budget controller has observed the current generation. Compare its counts with the Deployment and require two healthy pods, one required pod and one allowed disruption.
5. Emit only a sanitized summary of the observed counts, state, time, versions and HTTP results. Exclude raw snapshots, UIDs, IPs, credentials and file paths. Print the summary only after successful checks and cluster cleanup.

## Sources and scope

- [Kustomize with kubectl](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/), [PodDisruptionBudgets](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/).
- [Official kind v0.33.0 release](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) (binary and Kubernetes 1.37.0 node image); [release API with binary digest](https://api.github.com/repos/kubernetes-sigs/kind/releases/tags/v0.33.0).
- [Official Docker Hub BusyBox 1.37.0 Linux/AMD64 manifest](https://hub.docker.com/layers/library/busybox/1.37.0/images/sha256-aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a).
- [Kubernetes Deployment behavior](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/), [kubectl installation/checksum](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/).

This lab checks one controlled readiness failure and workload rollback. It is not a security certification, traffic-load test, network outage exercise, OpenShift live cluster or cluster-version downgrade.
