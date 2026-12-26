# GitOps with Argo CD · Who restored the desired state?

[Deutsch](README.md) · **English** · [Incident triage](../README.en.md) · [Compare five states](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=en#gitops)

**Self-healing on K3s** · A manual edit changed the ConfigMap from `green` to `violet`. Argo CD restored `green` while Git stayed at G2.

**Restore through Git** · Only the new G3 commit changed the desired value back to `blue`. The [kind readiness experiment](../kind-lab/README.en.md) tests a separate Deployment rollback without a GitOps controller.

**Live evidence** · Argo CD 3.6.7 performed the sync, automatic repair and Git-based return on a disposable [K3s guest](k3s-vm/SOURCES.en.md). The [run receipt](k3s-vm/receipt.json) includes the four access checks and five observations. Check it offline with `python -B k3s-vm/verify_cluster.py`. The kind-specific adapter below has not been run on a cluster.

| Phase | Branch `main` | `banner.data.colour` | Required evidence |
| --- | --- | --- | --- |
| G1 | `dab7ac81b0d7` | 🔵 `blue` | Initial automated sync and observed ConfigMap |
| G2 | `1e99aca917bd` | 🟢 `green` | New commit and new object version |
| Drift | still G2 | 🟣 `violet` | API server response to a conditional patch |
| Self-heal | still G2 | 🟢 `green` | Fresh automated Argo operation and repaired object with the same UID |
| G3 | `081719ac0226` | 🔵 `blue` | New commit with the G1 tree and another sync |

## Check locally

Run from `argocd-lab` with Python 3.11+ and Git 2.40+. The Python standard library is sufficient.

```sh
python -B -m unittest discover -v
python -B lab.py offline
python -B lab.py probe
```

- **Tests and offline** need no network. [history.py](history.py) writes a temporary bare repository using a fixed lab identity and timestamps, without user configuration, hooks or remotes. The command prints full commit and tree IDs. Tests simulate Kubernetes responses, wrong revisions, stale operations, missing drift and timeouts.
- **probe** briefly binds an ephemeral IPv4 loopback port. A second local Git repository fetches all three revisions over [smart HTTP](source.py) and reads the actual JSON file after each fetch. Two requests to write endpoints and one request for Git configuration must return HTTP 403. No push runs. The listener and temporary repositories are removed afterwards.

## Separate kind entry point

The timeout-based checks below apply to kind. The [K3s variant](k3s-vm/SOURCES.en.md) uses paired positive checks and explicit connection refusals. Run kind exclusively on the [prepared isolated runner](RUNNER.en.md) with a fresh disposable cluster, verified tools and preloaded local images. The Git image needs `/usr/bin/python3` and `/usr/bin/git` with bundle and upload-pack support. The cluster must enforce network policies. The service requires private IPv4. Never connect this exercise to an existing cluster.

```sh
python -B lab.py live
```

1. [resources.py](resources.py) builds an internal Git source from a bundle. The Pod reads a ConfigMap volume, runs without a service account token and accepts read-only Git requests. A NetworkPolicy admits only Pods in the `argocd` namespace with the repo-server label. The egress denial is declared and is not actively exercised here. Unauthenticated HTTP is confined to synthetic data in the isolated cluster.
2. Before creating the application, four separate [probe Pods](policy_check.py) access the private ClusterIP directly. With the expected label and namespace, smart HTTP must advertise G1 both before and after the negative controls. A wrong label or namespace must each cause two TCP connection timeouts. DNS or HTTP failures cannot pass. An extra readiness gate keeps the probes out of the Argo service's ready endpoints. These four paths exercise ingress only and cannot establish complete isolation.
3. The `AppProject` permits only this source, the `lab-target` destination and ConfigMaps. The `Application` follows `main:config` with automated sync and self-healing enabled, and pruning disabled. Project restrictions apply to this application. Argo CD Core itself has broader cluster privileges.
4. [lab.py](lab.py) requires a full revision match, `Synced`, `Healthy`, a successful automated operation targeting the ConfigMap and its actual value. The only patch to the target tests UID, object version and `green` first. The lab makes only reads between confirmed drift and repair. For the same ConfigMap and UID, the [numeric resource version](https://kubernetes.io/docs/reference/using-api/api-concepts/#resource-versions) must strictly increase at each step from G1, including the patch response. Kubernetes 1.35+ requires this ordering for the resource type. G3 is created only after confirmed repair.
5. The Git source gets 50 seconds to start and each probe Pod has a 35-second observation window. Each revision has up to 300 seconds for volume projection and reconciliation. Repair has 90 seconds. Observations poll roughly every two seconds. Future CI should reserve at most 30 minutes including startup and cleanup. Only reviewed code belongs on this runner.

JSON output separates `mode`, `phase` and `status`. Exit 2 means blocked, exit 1 incomplete. Only exit 0 in **live** with four successful ingress checks, five matching events, `cluster_cleanup=confirmed` and `scratch_cleanup=confirmed` qualifies as live evidence. The operator must also verify destruction of the enclosing disposable VM. Never fall back to another context.

**Interview question** – Why is `Synced` insufficient? It may still describe a previous reconciliation. The patch response proves drift. An unchanged UID, new object version and later automated operation at G2 demonstrate repair in the isolated experiment. G3 demonstrates a deliberate change in desired state. The ConfigMap cannot establish application availability or production experience.

[Argo CD · declarative setup](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/) · [Self-heal and intervals](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [Kubernetes · ConfigMap projection](https://kubernetes.io/docs/concepts/configuration/configmap/) · [Git · smart HTTP](https://git-scm.com/docs/gitprotocol-http)
