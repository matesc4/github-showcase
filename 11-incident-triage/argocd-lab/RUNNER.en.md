[Deutsch](RUNNER.md) · **English** · [Experiment](README.en.md)

# Runtime contract for the cluster experiment

**kind-specific contract.** The [verified K3s run](k3s-vm/SOURCES.en.md) uses a separate guest adapter. The [adapter](runner.py) requires a separately audited, single-use VM. The source does not include that VM, its offline images or a destruction receipt. It installs nothing on a workstation. Without guest attestation, `python -B lab.py live` exits with `blocked` and code 2 before contacting any cluster. Missing CRI digests or ineffective ingress rules can only be detected after startup. These failures trigger a cleanup attempt and exit code 1.

## Guarantees required from the supervisor

A trusted supervisor starts one reviewed copy under an unprivileged local account in a fresh Linux guest (x86_64, Python 3.13, Git 2.40 or later). Access to the Docker daemon effectively grants root within the guest. Keep host sockets and shared folders, cloud metadata, user profiles, repository secrets, arbitrary pull requests and external networking out of the guest. There must be no interface to an employer network or the Internet. Enforce this boundary outside the workload even if the experiment fails.

- 2 to 4 vCPUs, 4 to 8 GiB allocated RAM, 8 to 32 GiB capped disk. Confirm sufficient space to unpack the staged images. The Docker engine must start with only the trusted images and preconfigured networks, no containers or volumes.
- Local Docker socket `/run/docker.sock`. Pre-create an empty internal `kind` bridge named `labkind0` at the interface level. Only `lo` and optionally `docker0` may coexist with it. Use private IPv4 networks within the guest. Mount nothing from the actual host. The kind API binds to `127.0.0.1` inside the VM. Enforce [NetworkPolicy](https://kubernetes.io/docs/concepts/services-networking/network-policies/). Four active ingress checks supplement the supervisor's assertion.
- Time since boot matters. Finish provenance checks in the first 120 seconds. Allow up to 1,500 seconds for experiment commands and 150 seconds for cluster cleanup. The supervisor must stop and destroy the VM by 1,800 seconds of uptime even if the adapter hangs or crashes. Phase limits are ceilings and may be cut short by the overall deadline.

## Offline inputs

Stage regular files inside the guest, owned by root, with no symlinks or group or world write access. The same ownership and write restrictions apply to their ancestors. Use the following files in `/opt/portfolio-lab`.

| File | Origin and check |
|---|---|
| `kind`, `kubectl` | [kind v0.33.0](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) and [kubectl v1.37.0](https://dl.k8s.io/release/v1.37.0/bin/linux/amd64/kubectl.sha256), Linux amd64. SHA-256 values are pinned in the adapter. The pinned kind node image must resolve locally by digest. |
| `core-install.yaml` | Unmodified [Argo CD Core v3.6.7](https://github.com/argoproj/argo-cd/blob/803c55c4f03d8800ec228b9c24dd302c23df2ec1/manifests/core-install.yaml) file. After verifying the SHA, the adapter adjusts only six image references and their pull policies for offline use. |
| `argo.tar`, `redis.tar` | Trusted image archives for Argo CD 3.6.7 and Redis 8.10.1-alpine. The approved repo digests must appear in the node's CRI inventory after import. |
| `source.tar` | Reviewed Linux amd64 image containing `/usr/bin/python3`, `/usr/bin/git`, Git subcommands and the Python standard library. Run as UID/GID 10001 with a read-only root filesystem and no package downloads. Only the Git pod has a bounded scratch volume at `/tmp`. |

The supervisor provisions a root-protected JSON file at `/run/portfolio-lab.json` smaller than 8 KiB. This is a local trust assumption. The guest cannot independently prove external isolation, provenance, disk quotas or final VM disposal. Never manufacture a ticket on an existing machine or approve unverified inputs.

| Field | Required value |
|---|---|
| `version`, `boot_id` | Number 1 and the exact boot ID of this guest |
| `disposable`, `exclusive`, `offline`, `policy_enforced` | Each must be boolean `true` following supervisor checks |
| `disk_cap_gib`, `destroy_at_uptime_s` | Actual disk cap in GiB and the number 1800 |
| `sha256` | Object with `docker` and `git` for binaries in `/usr/bin` plus the three archive filenames including `.tar`. Each value is the approved file digest in 64 lowercase hex characters. |
| `images` | Object with `argo`, `redis` and `source`. Each value consists of the repository from `IMAGES` in [runner.py](runner.py), `@sha256:` and 64 lowercase hex characters. Archive and image digests are different values. |

## Evidence and failure handling

The first admitted run claims the VM atomically. The empty marker `/tmp/.portfolio-lab-started` stays until the VM is destroyed. Never reuse the VM. The adapter uses only its new kubeconfig with an explicit context and verifies the node label, name and image ID. Argo CD Core has broader privileges within the disposable cluster than the AppProject grants to the lab application.

Only the owned kind cluster is deleted. Ambiguous ownership stops targeted deletion. Independent checks cover Docker containers, volumes, cluster inventory, bridge endpoints and the temporary directory. Both `cluster_cleanup` and `scratch_cleanup` must be `confirmed`. Inside the VM, `vm_disposal` remains `external_confirmation_required`. The supervisor must separately confirm destruction for the same run. Until then, or if output is missing, the overall result is incomplete. Never export kubeconfigs, tickets, raw logs or image archives as evidence.
