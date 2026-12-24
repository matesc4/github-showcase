"""Narrow, offline guest adapter. Trust boundary and provisioning contract in RUNNER.en.md."""
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import secrets
import socket
import stat
import subprocess
import tempfile
import time

KIT = Path("/opt/portfolio-lab")
TICKET = Path("/run/portfolio-lab.json")
ONCE = Path("/tmp/.portfolio-lab-started")
DOCKER = Path("/run/docker.sock")
KIND = "aee6151561422756b764a4ae28e7f44cda5af5a9eead3cc9985112b1de8d8e0d"
KUBECTL = "6129359f4e1f3848a5572ccb0b26cf28b8ca08cef38c95a765b2f64a2c961a2f"
CORE = "4ef58c3726ada9932de025ac6891cf473e2aefacfbf4d70b63a44f287947094f"
NODE = "kindest/node:v1.37.0@sha256:a1ed56cfb0e7b93589bdf97c8cd566405a265939e3620fc4f5de89adff580ae5"
ARGO = "quay.io/argoproj/argocd"
REDIS = "public.ecr.aws/docker/library/redis"
SOURCE = "lab.invalid/source"
IMAGES = {"argo": ARGO, "redis": REDIS, "source": SOURCE}
DIGEST = r"[0-9a-f]{64}"
WORK_SECONDS, CLEANUP_SECONDS = 1500, 150


class Blocked(Exception):
    """Only safe, constant preflight diagnostics may escape to the caller."""


def need(ok, message):
    if not ok:
        raise Blocked(message)


def trusted(path, directory=False):
    for entry in (path, *path.parents):
        st = entry.lstat()
        mode = stat.S_ISDIR if entry != path or directory else stat.S_ISREG
        need(mode(st.st_mode) and st.st_uid == 0 and not st.st_mode & 0o022,
             "Provisioning files must be sealed by the guest supervisor")


def checked(path, expected):
    trusted(path)
    need(re.fullmatch(DIGEST, expected) and 0 < path.stat().st_size <= 2**31,
         "Invalid local artifact specification")
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "sha256").hexdigest()
    need(actual == expected, "Pinned artifact mismatch")


def validate(ticket, boot, uptime, interfaces, cpus, ram_kib):
    need(type(ticket["version"]) is int and ticket["version"] == 1 and ticket["boot_id"] == boot and bool(boot)
         and all(ticket[k] is True for k in ("disposable", "offline", "exclusive", "policy_enforced"))
         and 0 <= uptime < 120 and ticket["destroy_at_uptime_s"] == 1800,
         "Missing fresh single-use guest attestation")
    need(2 <= cpus <= 4 and 3*2**20 <= ram_kib <= 8*2**20
         and 8 <= ticket["disk_cap_gib"] <= 32, "Guest budget out of range")
    need({"lo", "labkind0"} <= interfaces <= {"lo", "docker0", "labkind0"},
         "Unexpected network interface")
    for key in ("docker", "git", "argo.tar", "redis.tar", "source.tar"):
        need(re.fullmatch(DIGEST, ticket["sha256"][key]), "Incomplete sealed tool inventory")
    for key, repo in IMAGES.items():
        need(re.fullmatch(re.escape(repo) + "@sha256:" + DIGEST, ticket["images"][key]),
             "Invalid offline image reference")


def preflight():
    need(platform.system() == "Linux" and platform.machine() == "x86_64"
         and "microsoft" not in platform.release().lower(),
         "Requires a dedicated offline Linux x86_64 guest, not Windows or WSL")
    need(os.geteuid() != 0 and not Path("/.dockerenv").exists()
         and not Path("/run/.containerenv").exists(), "Requires a non-root disposable VM session")
    try:
        trusted(TICKET)
        need(TICKET.stat().st_size <= 8192, "Oversized guest ticket")
        ticket = json.loads(TICKET.read_bytes())
        validate(ticket, Path("/proc/sys/kernel/random/boot_id").read_text().strip(),
                 float(Path("/proc/uptime").read_text().split()[0]),
                 {n for _, n in socket.if_nameindex()}, os.cpu_count(),
                 int(Path("/proc/meminfo").read_text().splitlines()[0].split()[1]))
        sock = DOCKER.lstat()
        need(stat.S_ISSOCK(sock.st_mode) and sock.st_uid == 0 and not sock.st_mode & 2,
             "Missing private guest Docker socket")
        for path, digest in [(KIT/"kind", KIND), (KIT/"kubectl", KUBECTL),
                             (KIT/"core-install.yaml", CORE)]:
            checked(path, digest)
        for name in ("docker", "git", "argo.tar", "redis.tar", "source.tar"):
            checked((Path("/usr/bin") if name in ("docker", "git") else KIT)/name,
                    ticket["sha256"][name])
        need(float(Path("/proc/uptime").read_text().split()[0]) < 120, "Staging window expired")
        return {key: ticket["images"][key] for key in IMAGES}
    except (OSError, ValueError, TypeError, KeyError, IndexError):
        raise Blocked("Missing or invalid offline runner assets or guest attestation") from None


def manifest(data, images):
    """Adapt only the exact, pre-audited upstream Core manifest. Never use a tag at runtime."""
    if hashlib.sha256(data).hexdigest() != CORE:
        raise Blocked("Unapproved Argo CD Core manifest")
    text = data.decode()
    for ref, key, count in [(ARGO+":v3.6.7", "argo", 5), (REDIS+":8.10.1-alpine", "redis", 1)]:
        text, changed = re.subn(r"^        image: " + re.escape(ref) + "$",
                                "        image: " + images[key], text, flags=re.M)
        need(changed == count, "Unexpected Core image layout")
    text = re.sub(r"^        imagePullPolicy: (Always|IfNotPresent)\n", "", text, flags=re.M)
    text, changed = re.subn(r"^(        image: [^\n]+)$", r"\1\n        imagePullPolicy: Never",
                            text, flags=re.M)
    need(changed == 6, "Unexpected Core image count")
    return text.encode()


class Guest:
    def __init__(self, base, images):
        self.home = base
        self.images, self.image = images, images["source"]
        self.git = "/usr/bin/git"
        self.run_id = secrets.token_hex(6)
        self.name = "argo-" + self.run_id
        self.context = "kind-" + self.name
        self.node = self.name + "-control-plane"
        self.config = str(base/"config")
        self.deadline = time.monotonic() + WORK_SECONDS
        self.env = dict(PATH=f"{KIT}:/usr/bin:/bin", LC_ALL="C", HOME=str(base), TMPDIR=str(base),
                        DOCKER_CONFIG=str(base/"docker"), DOCKER_HOST="unix://" + str(DOCKER),
                        KIND_EXPERIMENTAL_PROVIDER="docker", KUBECONFIG=self.config)

    def run(self, tool, *args, data=None, limit=30):
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise TimeoutError("Guest deadline")
        path = Path("/usr/bin/docker") if tool == "docker" else KIT/tool
        result = subprocess.run([str(path), *args], input=data, capture_output=True,
                                stdin=subprocess.DEVNULL if data is None else None,
                                timeout=min(limit, remaining), cwd=self.home, env=self.env, check=True)
        return result.stdout

    def kubectl(self, args, stdin=None):
        if not args or args[0] not in {"create", "get", "patch", "apply", "rollout"} or any(
                a.split("=")[0] in {"--context", "--server", "-s", "--kubeconfig", "--cluster",
                                    "--user", "--token", "--as", "--raw"} for a in args):
            raise ValueError("Invalid command")
        return self.run("kubectl", "--kubeconfig", self.config, "--context", self.context,
                        "--request-timeout=100s", *args, data=stdin, limit=110)

    def idle(self):
        return not (self.run("docker", "ps", "-aq").strip()
                    or self.run("docker", "volume", "ls", "-q").strip())

    def prepare(self):
        need(self.idle(), "Guest engine is occupied")
        info, = json.loads(self.run("docker", "network", "inspect", "kind"))
        need(info["Driver"] == "bridge" and info["Internal"] is True and not info["Containers"]
             and info["Options"]["com.docker.network.bridge.name"] == "labkind0",
             "Isolated empty kind bridge required")
        image, = json.loads(self.run("docker", "image", "inspect", NODE))
        need(image["Architecture"] == "amd64" and image["Os"] == "linux"
             and any(x in (NODE.replace(":v1.37.0", ""), "docker.io/"+NODE.replace(":v1.37.0", ""))
                     for x in image["RepoDigests"]), "No pinned local kind node")
        self.node_id = image["Id"]
        self.core = manifest((KIT/"core-install.yaml").read_bytes(), self.images)
        (self.home/"kind.yaml").write_text(
            "kind: Cluster\napiVersion: kind.x-k8s.io/v1alpha4\n"
            "networking:\n  apiServerAddress: 127.0.0.1\n  apiServerPort: 0\n"
            "nodes:\n- role: control-plane\n", encoding="ascii")

    def owned(self):
        names = self.run("docker", "ps", "-a", "--filter", "label=io.x-k8s.kind.cluster="+self.name,
                         "--format", "{{.Names}}").decode().splitlines()
        if not names:
            return False
        if names != [self.node] or self.run("docker", "inspect", "--format", "{{.Image}}",
                                           self.node).decode().strip() != self.node_id:
            raise RuntimeError("Ownership mismatch")
        return True

    def start(self):
        self.run("kind", "create", "cluster", "--name", self.name, "--config",
                 str(self.home/"kind.yaml"), "--kubeconfig", self.config, "--image", NODE,
                 "--wait", "120s", "--retain", limit=190)
        if not self.owned():
            raise RuntimeError("Missing lab node")
        server = self.run("kubectl", "--kubeconfig", self.config, "--context", self.context,
                          "config", "view", "--minify", "-o", "jsonpath={.clusters[0].cluster.server}")
        match = re.fullmatch(rb"https://127\.0\.0\.1:(\d{4,5})", server)
        if not match or not 1024 <= int(match[1]) <= 65535:
            raise RuntimeError("Unexpected API endpoint")
        for key in IMAGES:
            self.run("kind", "load", "image-archive", "--name", self.name,
                     str(KIT/(key+".tar")), limit=70)
        inventory = json.loads(self.run("docker", "exec", self.node, "crictl", "images", "-o", "json"))
        present = {d for i in inventory["images"] for d in (i.get("repoDigests") or [])}
        if not set(self.images.values()) <= present:
            raise RuntimeError("Image digest missing after import")
        self.kubectl(["create", "namespace", "argocd"])
        self.kubectl(["apply", "-n", "argocd", "--server-side", "-f", "-"], self.core)
        for resource in ("deployment/argocd-redis", "deployment/argocd-repo-server",
                         "deployment/argocd-applicationset-controller",
                         "statefulset/argocd-application-controller"):
            self.kubectl(["rollout", "status", resource, "-n", "argocd", "--timeout=90s"])

    def finish(self):
        self.deadline = time.monotonic() + CLEANUP_SECONDS
        if self.owned():
            self.run("kind", "delete", "cluster", "--name", self.name,
                     "--kubeconfig", self.config, limit=100)
        if self.owned() or not self.idle() or self.run("kind", "get", "clusters").strip():
            raise RuntimeError("Cluster or volume cleanup unconfirmed")
        info, = json.loads(self.run("docker", "network", "inspect", "kind"))
        if info["Containers"]:
            raise RuntimeError("Lab endpoint remains")


def claim():
    # A supervisor-owned disposable guest has one attempt, even after failure.
    # The empty sentinel expires only with the VM. Never clear or reuse it.
    try:
        ONCE.mkdir(mode=0o700)
    except OSError:
        raise Blocked("Guest already claimed or single-use marker unavailable") from None


@contextmanager
def session(report):
    report["cluster_cleanup"] = "not_started"
    images = preflight()
    report["vm_disposal"] = "external_confirmation_required"
    claim()
    scratch = tempfile.TemporaryDirectory(dir="/tmp", prefix="argo-")
    report["scratch_cleanup"] = "unconfirmed"
    try:
        with scratch as name:
            guest = Guest(Path(name), images)
            report["run_id"] = guest.run_id
            try:
                guest.prepare()
            except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError):
                raise Blocked("Guest Docker or pinned offline kit unavailable") from None
            report["cluster_cleanup"] = "unconfirmed"
            try:
                guest.start()
                yield guest
            finally:
                guest.finish()
                report["cluster_cleanup"] = "confirmed"
    finally:
        if Path(scratch.name).exists():
            raise RuntimeError("Guest scratch remains")
        report["scratch_cleanup"] = "confirmed"
