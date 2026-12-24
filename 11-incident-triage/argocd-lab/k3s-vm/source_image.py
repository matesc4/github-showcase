"""Build a guest-local OCI archive before k3s starts. Never distribute this image."""
import hashlib
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tarfile


def require_guest():
    if (len(sys.argv) != 2 or sys.platform != "linux" or sys.version_info[:2] != (3, 14)
            or os.uname().machine != "x86_64"
            or Path("/sys/class/dmi/id/product_name").read_text().strip() != "Portfolio-K3s-Lab"
            or {p.name for p in Path("/sys/class/net").iterdir()} != {"lo"}):
        raise SystemExit("Requires the isolated Portfolio-K3s-Lab guest before cluster startup")
    release = Path("/usr/lib/os-release").read_text().splitlines()
    if "ID=ubuntu" not in release or 'VERSION_ID="26.04"' not in release:
        raise SystemExit("Expected Ubuntu 26.04")


def add(archive, name, data=b"", mode=0o644, kind=tarfile.REGTYPE, link=""):
    info = tarfile.TarInfo(name.lstrip("/"))
    info.mode, info.type, info.linkname, info.size = mode, kind, link, len(data)
    archive.addfile(info, io.BytesIO(data))


def trusted(path, roots):
    dest = path.resolve(strict=True)
    st = dest.stat()
    if (not dest.is_file() or st.st_uid or st.st_mode & 0o022
            or not any(dest.is_relative_to(r) for r in roots)):
        raise RuntimeError("Unexpected guest file")
    return dest


def dependencies(binary):
    result = subprocess.run(["/usr/bin/ldd", str(binary)], check=True, timeout=10,
                            capture_output=True, text=True,
                            env={"PATH": "/usr/bin:/bin", "LC_ALL": "C"})
    for line in result.stdout.splitlines():
        if line.strip().startswith("linux-vdso.so.") or line.strip() == "statically linked":
            continue
        match = re.fullmatch(r"\s*(?:\S+ => )?(/(?:usr/)?lib(?:64)?/[^\s]+) \(0x[0-9a-f]+\)\s*", line)
        if not match or ".." in Path(match[1]).parts:
            raise RuntimeError("Unresolved or unexpected dependency")
        yield Path(match[1])


def layer_bytes():
    std = Path("/usr/lib/python3.14")
    git = trusted(Path("/usr/bin/git"), ["/usr/bin"])
    python = trusted(Path("/usr/bin/python3"), ["/usr/bin"])
    if python != Path("/usr/bin/python3.14") or git != Path("/usr/bin/git"):
        raise RuntimeError("Unexpected tool paths")
    files = {"/usr/bin/python3": python, "/usr/bin/git": git}
    binaries = {python, git}
    excluded = {"__pycache__", "dist-packages", "site-packages", "sitecustomize.py",
                "usercustomize.py"}
    for p in sorted(std.rglob("*")):
        if (excluded.intersection(p.parts) or p.is_symlink() or not p.is_file()
                or p.suffix in {".pyc", ".pyo"}):
            continue
        files[str(p)] = trusted(p, [std])
        if p.parent == std / "lib-dynload" and p.suffix == ".so":
            binaries.add(p)
    if len(binaries) <= 2 or "/usr/lib/python3.14/os.py" not in files:
        raise RuntimeError("Missing standard library")
    links = []
    for name in ("git", "git-clone", "git-upload-pack", "git-index-pack",
                 "git-pack-objects", "git-unpack-objects"):
        p = Path("/usr/lib/git-core") / name
        if not p.exists() or p.samefile(git):
            links.append(str(p))  # Git dispatches built-ins by argv[0].
        else:
            files[str(p)] = trusted(p, ["/usr/lib/git-core", "/usr/bin"])
            binaries.add(files[str(p)])
    for binary in sorted(binaries):
        for lib in dependencies(binary):
            files[str(lib)] = trusted(lib, ["/usr/lib", "/usr/lib64", "/lib", "/lib64"])
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w") as layer:
        dirs = {"/etc", "/tmp", "/input"}
        for name in [*files, *links]:
            dirs.update(str(p) for p in Path(name).parents if str(p) != "/")
        for d in sorted(dirs):
            add(layer, d, mode=0o1777 if d == "/tmp" else 0o755, kind=tarfile.DIRTYPE)
        add(layer, "etc/passwd", b"lab:x:10001:10001:lab:/tmp:/bin/false\n")
        add(layer, "etc/group", b"lab:x:10001:\n")
        for name, file in sorted(files.items()):
            add(layer, name, file.read_bytes(), 0o755 if file.stat().st_mode & 0o111 else 0o644)
        for name in links:
            add(layer, name, mode=0o777, kind=tarfile.SYMTYPE, link="/usr/bin/git")
    return buf.getvalue()


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def build():
    require_guest()
    layer = layer_bytes()
    with tarfile.open(sys.argv[1], "x") as archive:
        def blob(kind, data):
            digest = hashlib.sha256(data).hexdigest()
            add(archive, "blobs/sha256/" + digest, data)
            return {"mediaType": "application/vnd.oci.image." + kind, "size": len(data),
                    "digest": "sha256:" + digest}

        add(archive, "oci-layout", encode({"imageLayoutVersion": "1.0.0"}))
        desc = blob("layer.v1.tar", layer)
        platform = {"architecture": "amd64", "os": "linux"}
        config = blob("config.v1+json", encode({
            **platform, "config": {"User": "10001:10001", "WorkingDir": "/",
                                   "Env": ["PATH=/usr/bin", "HOME=/tmp"]},
            "rootfs": {"type": "layers", "diff_ids": [desc["digest"]]}
        }))
        manifest = blob("manifest.v1+json", encode({
            "schemaVersion": 2, "mediaType": "application/vnd.oci.image.manifest.v1+json",
            "config": config, "layers": [desc]
        }))
        manifest.update(platform=platform, annotations={
            "io.containerd.image.name": "lab.invalid/source:1",
            "org.opencontainers.image.ref.name": "1"
        })
        add(archive, "index.json", encode({"schemaVersion": 2, "manifests": [manifest]}))
    print("lab.invalid/source@" + manifest["digest"])


if __name__ == "__main__":
    build()
