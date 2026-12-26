**Deutsch** · [English](README.en.md) · [Alle Demos](../README.de.md)

# Incident-Lab: Fehlereingrenzung mit Belegen

**[Zum Kubernetes-Versuch mit kind](kind-lab/README.md)** · Als der neue Pod die Readiness-Prüfung nicht bestand, blieben beide ursprünglichen Endpunkte bereit. Der Test verglich die Pod-UIDs, setzte das Deployment gezielt zurück und prüfte HTTP erneut. Die drei Stichproben belegen keine lückenlose Verfügbarkeit.

Dieser Versuch läuft ohne GitOps-Controller. Im separaten K3s-Versuch korrigierte Argo CD den manuellen Eingriff bei gleichem Git-Stand. Erst ein neuer Commit änderte den Sollwert zurück. Beim Prozess-Failover auf einem Rechner ging in jedem der zehn Läufe eine von 32 Anfragen verloren.

[Offline-Demo öffnen](index.html?lang=de) · [GitOps mit Argo CD](argocd-lab/README.md) · [Failover messen](failover-lab/README.md) · [Messungen ansehen](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=de)

Ein Kubernetes-Status liefert einen Hinweis, erklärt aber nicht zwingend das Geschehen. Sechs frei erfundene Störungsfälle zeigen, wie man ein Symptom von einem belegten Befund trennt. Wähle einen Fall, prüfe die Beobachtungen und vergleiche den vorschnellen Schluss mit der zurückhaltenden Einschätzung und einer vorgeschlagenen lesenden Folgeprüfung.

| Störungsfall | Lernziel |
|---|---|
| Wiederholte Neustarts | CrashLoopBackOff allein ist keine Erklärung. Der aktuelle Beendigungsgrund OOMKilled stützt den Befund, aber nicht die Ursache des Speicherdrucks. |
| [Rollout stockt](kind-lab/README.md) | Running ist nicht Ready; eine fehlgeschlagene Readiness-Probe belegt keinen Neustart. |
| Name nicht gefunden | Die betreffende Service-Abfrage schlug fehl, während eine Kontrollabfrage erfolgreich war. Ein clusterweiter DNS-Ausfall ist nicht belegt. |
| Anfrage abgelehnt | Die passende Autorisierungsablehnung stützt fehlenden Zugriff, nicht die Unerreichbarkeit der API. |
| Alter Fehler | Eine alte und eine aktuelle, aber fremde Beobachtung verwerfen. Die Ursache bleibt offen. |
| Widersprüchliche Ansichten | Widersprüchliche Beobachtungen zum gleichen Ziel abgleichen. |

## Zwei Prüfwege

Der [Pages-Workflow](../.github/workflows/pages.yml) startet über [das Prüfskript](../scripts/test_incident_labs.py) mindestens 44 Offline-Tests. Davon entfallen 28 auf Argo CD, 6 auf K3s-Belege und 10 auf Failover. Der separate [CI-Workflow](../.github/workflows/ci.yml) prüft die Demo und startet zusätzlich einen temporären Kubernetes-Cluster für Readiness und Rollback. [Lauf 27](https://github.com/matesc4/github-showcase/actions/runs/51946094602) zeigt diesen Versuch.

## Ausführen und testen

Showcase-ZIP entpacken und die Demo-Seite in einem modernen Browser öffnen. Sie funktioniert offline und benötigt weder Berechtigungen noch Verbindungen zu einem Cluster.

Mit Node.js ab Version 22 in diesem Ordner:

~~~sh
node --test test.mjs
~~~

Die Tests verwenden den eingebauten Node-Test-Runner und führen dieselben JavaScript-Funktionen wie die Offline-Seite aus, einschließlich beider Sprachvarianten in einer vereinfachten DOM-Simulation. Keine npm-Abhängigkeiten.

## Umfang und Grenzen

Die manuell erstellten Beobachtungen verwenden erfundene Zielkennungen statt realer Kubernetes-Objekt-UIDs. Das vereinfachte Regelwerk nutzt zur Veranschaulichung ein Fünf-Minuten-Fenster und prüft strukturierte Felder auf exakte Gleichheit. Reale Fehlereingrenzung erfordert unter anderem eindeutige Workload-Identitäten, nachvollziehbare Quellen, Erfassungszeiten, Berechtigungen, passende Aktualitätsanforderungen und eine breitere Diagnose. Ein OOM-Beendigungsgrund kann dabei nur ein Hinweis unter mehreren sein.

Der Simulator greift nicht auf Cluster zu, führt keine Werkzeuge aus, nimmt keine automatische Behebung vor, bewertet kein LLM und misst keine Produktivleistung. Widersprüche oder gleichzeitig passende Übungsregeln führen bewusst nicht zu einer eindeutigen Schlussfolgerung. Es handelt sich um eine Lern-Demo, nicht um eine produktive Entscheidungslogik.

Hintergrundwissen (offizielle Kubernetes-Dokumentation): [Pod-Lebenszyklus](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/), [Probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/), [DNS](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/), [Autorisierung](https://kubernetes.io/docs/reference/access-authn-authz/authorization/). Übungsinhalte und Quellcode wurden eigenständig erstellt.

[Deutsche Showcase-Übersicht](../README.de.md) · [English](README.en.md)
