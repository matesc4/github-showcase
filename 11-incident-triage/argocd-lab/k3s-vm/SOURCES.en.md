[Deutsch](QUELLEN.md) · **English**

# K3s experiment provenance and scope

The experiment uses the existing [lab sequence](../lab.py), Git history and Argo resources. The [supervisor](supervise.py) starts a separate KVM guest with four virtual CPUs, 5,632 MiB RAM and a 12 GiB virtual system disk. It has no network adapter, port forwarding, shared host directories or connection to an existing cluster. Its read-only virtual CD holds the verified tools, images, manifests and lab code. A second serial channel carries the selected lab observations. The supervisor discards the guest, writable disk and virtual CD at the end. The time limit is 30 minutes.

## Execution

1. The [guest](guest.py) checks its identity, run ID, resource limits and the read-only CD contents. The [image builder](source_image.py) assembles Python, Git and their dependencies from the fresh guest into a local image for the read-only Git service. This image is never distributed.
2. The guest creates an internal dummy interface. The single K3s node has no route to the host network. All three application images must be present in the container runtime under their manifest digests. The [Argo CD Core](https://argo-cd.readthedocs.io/en/stable/operator-manual/core/) images have a pull policy of Never. The reconciliation interval is configured for 15 seconds without jitter. This setting does not guarantee response time.
3. The Git service must advertise G1 before and after both negative controls. The K3s policy engine may actively reject packets, so the adapter requires two refused connections for each wrong-label and wrong-namespace probe. While each negative probe runs, an authorized control pod must read G1 from the same service. The same Git pod must remain a ready endpoint at the checks. This verifies the behavior of these access paths. Firewall counter increases were not reliably measurable. The original kind adapter expects timeouts. Egress denial is declarative only.
4. Only then is the Application created. The driver performs reads only between recorded drift and observed self-healing. A new G3 commit restores G1's desired value. The [offline verifier](verify_cluster.py) checks the five observations, Git states, shared object identity, resource version order and cleanup. This experiment targets one ConfigMap on a single node.

## Inputs

- [Ubuntu 26.04 Server Cloud Image](https://cloud-images.ubuntu.com/releases/26.04/release/) for amd64. The signed checksum file was verified with the Ubuntu cloud keyring. The run receipt identifies the exact SHA-256. The latest image may change.
- QEMU 10.2.1, SeaBIOS, genisoimage and libraries were extracted from [Ubuntu packages](https://archive.ubuntu.com/ubuntu/) into a private temporary directory. The [package hashes](ubuntu-packages.sha256) were checked against signed Ubuntu indexes.
- [K3s v1.37.4+k3s1](https://github.com/k3s-io/k3s/releases/tag/v1.37.4%2Bk3s1) and its matching [air-gap archive](https://docs.k3s.io/installation/airgap). The [Argo CD Core manifest](https://github.com/argoproj/argo-cd/blob/803c55c4f03d8800ec228b9c24dd302c23df2ec1/manifests/core-install.yaml) is pinned to a commit.
- Argo CD v3.6.7 came from Quay. Redis 8.10.1-alpine came from Google's mirror of the official Docker Hub image. The guest uses the ECR repository name in the upstream manifest as a local alias. Equivalence with an ECR download was not tested. See [meta.json](meta.json) for the amd64 manifest digests and archive checksums.

## Verification

Run `python -B verify_cluster.py` to inspect the saved receipt without network access. The supervisor and guest scripts support technical review. A new cluster run requires external verified tools and images, intentionally excluded from this repository. Saved hashes check consistency. They cannot provide independent hardware attestation.
