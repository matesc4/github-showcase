# Wegwerf-Kubernetes: Readiness und Rollback prüfen

Diese Prüfung ergänzt die [fiktive Incident-Triage-Demo](../README.md). Sie führt einen echten Cluster-Versuch mit einem künstlichen HTTP-Inhalt `ready\n` aus, kein OpenShift-Deployment und keinen Produktionsvorfall.

## Beobachtetes Ergebnis

[GitHub-Actions-Lauf 51333254262, Job 158585616980](https://github.com/matesc4/github-showcase/actions/runs/51333254262/job/158585616980) war am 23. Dezember 2026 mit kind v0.33.0 und Kubernetes v1.37.0 erfolgreich. Das bereinigte Job-Protokoll hält fest:

| Messpunkt | Beobachtetes Ergebnis | HTTP |
| --- | --- | --- |
| Ausgangszustand | 2 bereite Replikate, 2 bereite Endpunkte | `ready` |
| Gezielter Fehler | `ProgressDeadlineExceeded`; 2 ursprüngliche bereite Endpunkte behalten, 1 neuer laufender, aber nicht bereiter Pod | `ready` |
| Workload-Rollback | 2 bereite Replikate, 2 bereite Endpunkte, Probe wiederhergestellt | `ready` |

Die Bereinigung des benannten Clusters wurde abgeschlossen. Dies sind Stichproben, kein Nachweis lückenloser Verfügbarkeit oder eines Produktions-SLA.

## Sicher ausführen

Ausschließlich in einem neuen GitHub-gehosteten Ubuntu-Linux-x64-Actions-Job (nicht selbst gehostet). Token nur lesend, keine gespeicherten Checkout-Zugangsdaten oder Repository-Secrets, kein `pull_request_target`, Job-Zeitlimit 20 Minuten. Node.js 24 und Docker werden benötigt. Das Skript verweigert nicht gehostete Systeme. Der verifizierte Lauf ist oben verlinkt; spätere Revisionen sind im Workflow-Verlauf einzusehen. Im Ordner dieser Dateien ausführen:

```sh
node --test test.mjs
node run.mjs
```

Der erste Befehl prüft die Beleg-Auswertung ohne Cluster. Der zweite lädt die festgelegte kind-Version mit geprüftem Release-SHA-256; für kubectl v1.37.0 wird die Prüfsumme des offiziellen Release-Endpunkts geprüft. Er erstellt einen zufällig benannten Wegwerf-kind-Cluster, benutzt eine separate kubeconfig und bei jedem Aufruf einen expliziten Kontext und Namespace. Bei der Bereinigung wird nur dieser namentlich bestimmte Cluster gelöscht. Keine externen Ports, keine Nutzung des Arbeitsplatz-Kontexts, kein externes Deployment. Knoten-, Workload- und Client-Images sind per Digest festgelegt. Ein eigener Client prüft HTTP über den internen Service. In Workload und Client wird kein Service-Account-Token eingehängt.

## Akzeptanzkriterien

1. Zwei aktualisierte und verfügbare Replikate, genau zwei bereite Pod-UIDs in den EndpointSlices und eine HTTP-Antwort `ready` aus dem Cluster.
2. Nur den Workload-Readiness-Pfad von `/healthz` auf einen fehlenden Pfad ändern. Ein zusätzlicher Pod ist zulässig, kein bisher verfügbarer Pod darf laut Rollout-Strategie ausfallen. Bei der aktuellen Deployment-Generation `ProgressDeadlineExceeded`, einen neuen laufenden, aber nicht bereiten Pod und dieselben zwei alten bereiten EndpointSlice-UIDs beobachten. Die HTTP-Prüfung gelingt weiterhin.
3. Nur die Deployment-Revision zurücksetzen, nicht die Cluster-Version. Zwei aktualisierte und verfügbare Replikate, zwei bereite Endpunkte, wiederhergestellte Probe und eine neue erfolgreiche HTTP-Prüfung beobachten.
4. Nur eine bereinigte Zusammenfassung der beobachteten Anzahlen, Zustände, Uhrzeit, Versionen und HTTP-Ergebnisse ausgeben; keine Rohdaten, UIDs, IPs, Zugangsdaten oder Dateipfade. Die Zusammenfassung wird erst nach erfolgreichen Prüfungen und Bereinigung des benannten Clusters ausgegeben. Stichproben beweisen keine lückenlose Verfügbarkeit dazwischen.

## Quellen und Grenzen

- [Offizieller kind-v0.33.0-Release](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) (Binary und Kubernetes-1.37.0-Knoten-Image); [Release-API mit Binary-Digest](https://api.github.com/repos/kubernetes-sigs/kind/releases/tags/v0.33.0).
- [Offizielles Docker-Hub-BusyBox-1.37.0-Linux/AMD64-Manifest](https://hub.docker.com/layers/library/busybox/1.37.0/images/sha256-aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a).
- [Kubernetes Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/), [kubectl-Installation/Prüfsumme](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/).

Die Prüfung deckt einen kontrollierten Readiness-Fehler und das Workload-Rollback ab. Sie ist keine Sicherheitszertifizierung, kein Lasttest, kein Netzwerk-Ausfalltest, kein echter OpenShift-Cluster und kein Downgrade der Cluster-Version.
