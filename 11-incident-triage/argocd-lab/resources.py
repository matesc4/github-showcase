"""Fixed lab resources. No external URL, deployed application code or Argo CD UI."""
import base64
from copy import deepcopy
import ipaddress
import re
from pathlib import Path
from history import TARGET

SOURCE = "lab-source"
CONTROL = "argocd"
NAME = "colour-lab"
URL = "http://git.lab-source.svc:8080/state.git"
DEST = {"server": "https://kubernetes.default.svc", "namespace": TARGET}


def argo():
    def resource(kind, spec):
        return {"apiVersion": "argoproj.io/v1alpha1", "kind": kind,
                "metadata": {"name": NAME, "namespace": CONTROL}, "spec": spec}
    return [
        resource("AppProject", {
            "sourceRepos": [URL], "destinations": [DEST],
            "clusterResourceBlacklist": [{"group": "*", "kind": "*"}],
            "namespaceResourceWhitelist": [{"group": "", "kind": "ConfigMap"}],
        }),
        resource("Application", {
            "project": NAME, "destination": DEST,
            "source": {"repoURL": URL, "path": "config", "targetRevision": "main",
                       "directory": {"recurse": False}},
            "syncPolicy": {"automated": {"selfHeal": True, "prune": False}},
        }),
    ]


def encoded(bundle):
    return base64.b64encode(bundle).decode("ascii")


def resources(image, bundle):
    if not re.fullmatch(r"[a-z0-9][a-z0-9./:_-]*@sha256:[0-9a-f]{64}", image):
        raise ValueError("An immutable image digest is required")
    labels = {"app": "lab-git"}

    def resource(kind, name, **fields):
        return {"apiVersion": "v1", "kind": kind, "metadata": {"name": name, "namespace": SOURCE},
                **fields}

    policy = resource("NetworkPolicy", "git-only", spec={
        "podSelector": {}, "policyTypes": ["Ingress", "Egress"], "egress": [],
        "ingress": [{
            "from": [{"namespaceSelector": {"matchLabels": {"kubernetes.io/metadata.name": CONTROL}},
                      "podSelector": {"matchLabels": {"app.kubernetes.io/name": "argocd-repo-server"}}}],
            "ports": [{"port": 8080, "protocol": "TCP"}],
        }],
    })
    policy["apiVersion"] = "networking.k8s.io/v1"
    pod = resource("Pod", "git", spec={
        "automountServiceAccountToken": False, "enableServiceLinks": False,
        "restartPolicy": "Never", "activeDeadlineSeconds": 1300,
        "securityContext": {"runAsNonRoot": True, "runAsUser": 10001, "runAsGroup": 10001,
                            "fsGroup": 10001, "seccompProfile": {"type": "RuntimeDefault"}},
        "containers": [{
            "name": "git", "image": image, "imagePullPolicy": "Never",
            "command": ["/usr/bin/python3", "-I", "-B", "/input/source.py"],
            "env": [{"name": "POD_IP", "valueFrom": {"fieldRef": {"fieldPath": "status.podIP"}}}],
            "ports": [{"containerPort": 8080}],
            "readinessProbe": {"tcpSocket": {"port": 8080}, "periodSeconds": 2},
            "securityContext": {"allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True,
                                "capabilities": {"drop": ["ALL"]}},
            "resources": {"requests": {"cpu": "50m", "memory": "32Mi"},
                          "limits": {"cpu": "500m", "memory": "128Mi", "ephemeral-storage": "64Mi"}},
            "volumeMounts": [{"name": "input", "mountPath": "/input", "readOnly": True},
                             {"name": "scratch", "mountPath": "/tmp"}],
        }],
        "volumes": [{"name": "input", "configMap": {"name": "input"}},
                    {"name": "scratch", "emptyDir": {"sizeLimit": "16Mi"}}],
    })
    pod["metadata"]["labels"] = labels
    return [
        *[{"apiVersion": "v1", "kind": "Namespace",
           "metadata": {"name": ns, "labels": {"pod-security.kubernetes.io/enforce": "restricted"}}}
          for ns in (SOURCE, TARGET)],
        policy,
        resource("ConfigMap", "input",
                 data={"source.py": Path(__file__).with_name("source.py").read_text(encoding="utf-8")},
                 binaryData={"state.bundle": encoded(bundle)}),
        resource("Service", "git", spec={"type": "ClusterIP", "selector": labels,
                                        "ports": [{"port": 8080, "targetPort": 8080}]}),
        pod,
    ]

def canaries(source_pod, service, oid):
    spec = service["spec"]
    address = ipaddress.IPv4Address(spec["clusterIP"])
    if (spec.get("type") != "ClusterIP" or spec.get("selector") != {"app": "lab-git"}
            or not any(address in ipaddress.ip_network(net) for net in
                       ("10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"))
            or not re.fullmatch("[0-9a-f]{40}", oid)):
        raise ValueError("Invalid in-cluster endpoint or initial revision")
    check = Path(__file__).with_name("policy_check.py").read_text(encoding="utf-8")
    role = "argocd-repo-server"
    for name, namespace, label, expected in (
        ("before", CONTROL, role, "allow"),
        ("wrong-label", CONTROL, "lab-other", "deny"),
        ("wrong-namespace", TARGET, role, "deny"),
        ("after", CONTROL, role, "allow"),
    ):
        pod = deepcopy(source_pod)
        pod["metadata"] = {"name": "lab-check-" + name, "namespace": namespace,
                           "labels": {"app.kubernetes.io/name": label}}
        settings = pod["spec"]
        # Never become a ready endpoint of the existing Argo repo-server Service.
        settings["readinessGates"] = [{"conditionType": "lab.invalid/never-ready"}]
        settings["activeDeadlineSeconds"] = 20
        del settings["volumes"]
        container = settings["containers"][0]
        for field in ("env", "volumeMounts", "ports", "readinessProbe"):
            del container[field]
        container["name"] = "check"
        container["command"] = ["/usr/bin/python3", "-I", "-B", "-c", check,
                                str(address), oid, expected]
        yield name, pod
