"""Build G1, G2, G3 in a new bare repository. No hooks, remote, inherited config or worktree."""
import json
from pathlib import Path
from source import run_git

TARGET = "lab-target"
OBJECT = "banner"
VALUES = ("blue", "green", "blue")


def manifest(value):
    return {"apiVersion": "v1", "kind": "ConfigMap",
            "metadata": {"name": OBJECT, "namespace": TARGET}, "data": {"colour": value}}


def encode(obj):
    return (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()


def generate(root, git):
    repo = Path(root) / "state.git"
    repo.mkdir()
    run_git(git, repo, ["init", "--bare", "--template=", "--initial-branch=main",
                        "--object-format=sha1"])
    revisions, trees = [], []
    for num, value in enumerate(VALUES, 1):
        when = f"2025-01-0{num}T00:00:00+00:00"
        env = {f"GIT_{role}_{key}": val for role in ("AUTHOR", "COMMITTER")
               for key, val in (("NAME", "GitOps Lab"), ("EMAIL", "lab@example.invalid"),
                                ("DATE", when))}

        def write(args, data):
            return run_git(git, repo, args, data, env).decode().strip()

        blob = write(["hash-object", "-w", "--stdin"], encode(manifest(value)))
        directory = write(["mktree"], f"100644 blob {blob}\tbanner.json\n".encode())
        tree = write(["mktree"], f"040000 tree {directory}\tconfig\n".encode())
        parents = ["-p", revisions[-1]] if revisions else []
        oid = write(["commit-tree", tree, *parents], f"G{num} set colour to {value}\n".encode())
        run_git(git, repo, ["update-ref", "refs/heads/main", oid, revisions[-1] if revisions else "0"*40])
        revisions.append(oid)
        trees.append(tree)
        if (run_git(git, repo, ["show", "main:config/banner.json"]) != encode(manifest(value))
                or write(["rev-list", "--reverse", "main"], b"").splitlines() != revisions
                or (num == 3 and (trees[0] != trees[2] or trees[0] == trees[1]))):
            raise ValueError("Unexpected Git tree or history")
        bundle = run_git(git, repo, ["bundle", "create", "-", "refs/heads/main", "HEAD"])
        yield {"stage": f"G{num}", "revision": oid, "value": value, "tree": tree}, bundle
