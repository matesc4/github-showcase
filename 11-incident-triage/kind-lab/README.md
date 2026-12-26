**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../../README.de.md)

# Kubernetes-Lab zu Readiness und Rollback

Ein neuer Pod läuft, besteht aber die Readiness-Prüfung nicht. Was passiert mit den bisherigen Endpunkten? Dieses Lab ergänzt die [fiktive Störungsanalyse](../README.md) um einen Versuch in einem temporären Kubernetes-Cluster mit `kind`. Eine kleine Testanwendung antwortet per HTTP mit `ready`.

## Beobachtetes Ergebnis

[CI-Lauf 27](https://github.com/matesc4/github-showcase/actions/runs/51946094602/job/160607299244) vom 26. Dezember 2026, 12:16 UTC · [Git-Revision `ceacc3a`](https://github.com/matesc4/github-showcase/tree/ceacc3a72b17f968e9b123cbb4b7e51264c6c803/11-incident-triage/kind-lab) · kind v0.33.0 · Kubernetes v1.37.0. Die [gespeicherte JSON-Ausgabe](run-27.json) enthält die Ergebnisse des Laufs mit Kustomize und PodDisruptionBudget.

| Messpunkt | Soll in Git | Prüfpfad im Deployment | Bereite Endpunkte | HTTP |
| --- | --- | --- | --- | --- |
| Vor dem Eingriff | 2 Replikate, `/healthz` | `/healthz` | 2 | `ready` |
| Rollout blockiert | 2 Replikate, `/healthz` | `/missing` | 2, dieselben Pod-UIDs | `ready` |
| Nach dem Rollback | 2 Replikate, `/healthz` | `/healthz` | 2 | `ready` |

Beim Fehler meldete das Deployment `ProgressDeadlineExceeded`. Ein zusätzlicher Pod lief mit `Ready=False`. Der Test setzte das Deployment gezielt auf die zuvor gelesene Revision zurück. Der Checkout belegt die Git-Revision. Die JSON-Ausgabe enthält keine numerischen Deployment-Revisionen. Vor und nach dem Fehler stimmte die Probe mit Git überein und das Budget erlaubte jeweils eine Verdrängung. Der Test entfernte den Cluster. **Drei erfolgreiche HTTP-Stichproben belegen keine durchgehende Verfügbarkeit.**

## GitOps-Prinzip im Lab

`kubectl apply -k` liest die [Kustomization](kustomization.yaml) mit zwei lokalen Ressourcen. Vor der Störung und nach dem Rollback vergleicht der Test die Readiness-Konfiguration mit dem [Sollzustand in Git](readiness-lab.json). Der Workflow wendet den Stand einmal an. Es läuft kein GitOps-Controller.

Das [PodDisruptionBudget](budget.yaml) gilt für `app=readiness-demo`. Bei zwei gesunden Pods und `minAvailable: 1` soll der Controller eine freiwillige Verdrängung über die Eviction-API erlauben. Ist nur noch ein Pod gesund, sinkt der Spielraum auf null. Der Test prüft diesen Grenzfall offline. Er löst keine Verdrängung aus. Den Rollout steuern `maxUnavailable: 0` und `maxSurge: 1` im Deployment, unabhängig vom Budget.

## Sicher ausführen

Für den vollständigen Versuch ist ein neuer, von GitHub gehosteter Ubuntu-Linux-Runner (x64) mit Node.js 24 und Docker erforderlich. Der [Workflow](../../.github/workflows/ci.yml) begrenzt den Job auf 20 Minuten. Verwende nur Leserechte, speichere beim Checkout keine Zugangsdaten und übergib keine Repository-Secrets. Verwende kein `pull_request_target`. Das Skript lehnt lokale und selbst gehostete Runner ab.

Im Lab-Verzeichnis prüft der erste Befehl die Auswertung ohne Cluster. Der zweite startet den Versuch im beschriebenen Actions-Job.

```sh
node --test test.mjs
node run.mjs
```

Das Skript prüft den Download von kind anhand der hinterlegten SHA-256-Prüfsumme und kubectl v1.37.0 anhand der offiziellen Prüfsumme. Es erstellt einen zufällig benannten Cluster mit eigener kubeconfig und gibt Kontext und Namespace explizit an. Die Bereinigung entfernt ausschließlich diesen Cluster.

Die Images für Knoten, Testanwendung und Client sind per Digest festgelegt. Ein eigener Client prüft den clusterinternen Service per HTTP. Weder Anwendung noch Client erhalten ein Service-Account-Token. Die Anwendung wird ausschließlich im Testcluster bereitgestellt.

## Akzeptanzkriterien

1. Zwei aktualisierte Replikate sind verfügbar. Die EndpointSlices verweisen auf genau zwei bereite Pods. Der Client erhält `ready`.
2. Der Test ändert den Prüfpfad von `/healthz` auf `/missing`. Der Rollout der aktuellen Deployment-Generation erreicht `ProgressDeadlineExceeded`. Ein zusätzlicher Pod hat den Status `Running` und `Ready=False`. Die beiden ursprünglichen Pod-UIDs stimmen mit den bereiten Endpunkten überein. Der Client erhält erneut `ready`.
3. Der Rollback stellt die vorige Deployment-Revision und den Prüfpfad `/healthz` wieder her. Die Kubernetes-Version bleibt gleich. Zwei aktualisierte Replikate sind verfügbar, zwei Endpunkte sind bereit und der Client erhält `ready`.
4. Vor der Störung und nach dem Rollback muss der Budgetstatus zur aktuellen Generation passen. Zwei gesunde Pods, ein erforderlicher Pod und eine erlaubte Verdrängung werden mit dem Deployment abgeglichen.
5. Erst nach allen Prüfungen und erfolgreicher Bereinigung gibt das Skript die Zusammenfassung aus. Sie enthält Anzahlen, Zustände, Zeitpunkt, Versionen und HTTP-Ergebnisse. Rohdaten, UIDs, IP-Adressen, Zugangsdaten und Dateipfade bleiben außen vor.

## Quellen und Grenzen

- [Kustomize mit kubectl](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/), [PodDisruptionBudgets](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/).
- [Offizieller kind-v0.33.0-Release](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) (Binary und Kubernetes-1.37.0-Knoten-Image); [Release-API mit Binary-Digest](https://api.github.com/repos/kubernetes-sigs/kind/releases/tags/v0.33.0).
- [Offizielles Docker-Hub-BusyBox-1.37.0-Linux/AMD64-Manifest](https://hub.docker.com/layers/library/busybox/1.37.0/images/sha256-aa0fa572d0630601cc88d8f42cd617c4703cef2448bef4a1dbfdcd7c64c39e8a).
- [Kubernetes Deployment](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/), [EndpointSlices](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/), [kubectl-Installation/Prüfsumme](https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/).

Die Prüfung deckt einen kontrollierten Readiness-Fehler und das Workload-Rollback ab. Sie ist keine Sicherheitszertifizierung, kein Lasttest, kein Netzwerk-Ausfalltest, kein echter OpenShift-Cluster und kein Downgrade der Cluster-Version.
