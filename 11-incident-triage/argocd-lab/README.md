# GitOps mit Argo CD · Wer hat den Sollzustand wiederhergestellt?

**Deutsch** · [English](README.en.md) · [Incident-Triage](../README.md) · [Fünf Zustände vergleichen](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=de#gitops)

**Selbstheilung auf K3s** · Ein manueller Eingriff änderte die ConfigMap von `green` auf `violet`. Argo CD stellte `green` wieder her. Git blieb währenddessen auf G2.

**Rücksetzung per Git** · Erst der neue Commit G3 änderte den Sollwert auf `blue`. Der [Readiness-Versuch mit kind](../kind-lab/README.md) prüft separat einen Deployment-Rollback ohne GitOps-Controller.

**Live-Nachweis** · Argo CD 3.6.7 hat den Sync, die automatische Reparatur und die Rückführung per Git in einer [K3s-Einweg-VM](k3s-vm/QUELLEN.md) ausgeführt. Der [Laufbeleg](k3s-vm/receipt.json) enthält vier Zugriffsprüfungen und fünf Beobachtungen. Mit `python -B k3s-vm/verify_cluster.py` lässt sich der Beleg offline prüfen. Der separate kind-Adapter unten wurde noch nicht im Cluster erprobt.

| Phase | Branch `main` | `banner.data.colour` | Was zählt als Beleg? |
| --- | --- | --- | --- |
| G1 | `dab7ac81b0d7` | 🔵 `blue` | Erster automatischer Sync und gelesene ConfigMap |
| G2 | `1e99aca917bd` | 🟢 `green` | Neuer Commit und neuer Objektstand |
| Drift | weiterhin G2 | 🟣 `violet` | Antwort des API-Servers auf den bedingten Patch |
| Self-heal | weiterhin G2 | 🟢 `green` | Frische automatische Argo-Operation und repariertes Objekt mit derselben UID |
| G3 | `081719ac0226` | 🔵 `blue` | Neuer Commit mit dem Git-Baum von G1 und neuer Sync |

## Lokal nachprüfen

Im Verzeichnis `argocd-lab` mit Python 3.11+ und Git 2.40+ ausführen. Die Python-Standardbibliothek genügt.

```sh
python -B -m unittest discover -v
python -B lab.py offline
python -B lab.py probe
```

- **Tests und offline** benötigen kein Netz. [history.py](history.py) schreibt in ein temporäres Bare-Repository mit fester Laboridentität, festen Zeitpunkten, ohne Benutzerkonfiguration, Hooks oder Remote. Der Befehl gibt alle Commit- und Baum-IDs aus. Die Tests simulieren Kubernetes-Antworten, falsche Revisionen, veraltete Operationen, fehlende Drift und Zeitüberschreitungen.
- **probe** öffnet kurz einen freien Port auf IPv4-Loopback. Ein zweites lokales Git-Repository holt alle drei Stände über [Smart HTTP](source.py) und liest die tatsächliche JSON-Datei nach jedem Abruf. Zwei Anfragen an die Schreibschnittstelle und ein Zugriff auf die Git-Konfiguration müssen HTTP 403 liefern. Es wird kein Push ausgeführt. Danach werden Listener und temporäre Repositories entfernt.

## Separater Einstieg mit kind

Die unten beschriebenen Timeout-Prüfungen gelten für kind. Die [K3s-Variante](k3s-vm/QUELLEN.md) prüft explizite Verbindungsablehnungen und zeitgleiche positive Kontrollen. kind ausschließlich auf dem [vorbereiteten isolierten Runner](RUNNER.md) mit einem frischen, kurzlebigen Cluster, vorab geprüften Werkzeugen und lokal geladenen Images ausführen. Das Git-Image benötigt `/usr/bin/python3` und `/usr/bin/git` einschließlich Bundle- und Upload-Pack-Unterstützung. Die Clusterumgebung muss Netzregeln wirksam durchsetzen. Der Dienst benötigt eine private IPv4-Adresse. Keine Verbindung zu einem bestehenden Cluster herstellen.

```sh
python -B lab.py live
```

1. [resources.py](resources.py) erzeugt eine interne Quelle aus einem Git-Bundle. Der Pod liest es aus einem ConfigMap-Volume, läuft ohne Service-Account-Token und akzeptiert nur lesende Git-Anfragen. Die NetworkPolicy erlaubt eingehend nur Pods im Namespace `argocd` mit dem Label des Repo-Servers. Die ausgehende Sperre ist deklariert und wird hier nicht aktiv getestet. Das Labor nutzt HTTP ohne Anmeldedaten ausschließlich für synthetische Daten im isolierten Cluster.
2. Vor dem Anlegen der Anwendung greifen vier kurzlebige [Prüf-Pods](policy_check.py) direkt auf die private ClusterIP zu. Mit passendem Label und Namespace muss Smart HTTP vor und nach den Negativproben G1 melden. Bei falschem Label oder falschem Namespace müssen jeweils zwei TCP-Verbindungsversuche auslaufen. Ein DNS- oder HTTP-Fehler erfüllt die Prüfung nicht. Eine zusätzliche Readiness-Bedingung verhindert, dass die Prüf-Pods den Argo-Dienst bedienen. Das prüft diese vier Zugriffswege, keine vollständige Netzisolation.
3. Das `AppProject` erlaubt genau diese Quelle, das Ziel `lab-target` und ausschließlich ConfigMaps. Die `Application` verfolgt `main:config` mit automatischem Sync, `selfHeal` und ohne Pruning. Die Projektrechte begrenzen diese Anwendung. Argo CD Core selbst hat weitergehende Clusterrechte.
4. [lab.py](lab.py) prüft für jeden Sync die vollständige Revision, `Synced`, `Healthy`, den erfolgreichen automatischen Operationseintrag für die ConfigMap und deren echten Wert. Vor dem einzigen Patch auf das Ziel testet es UID, Objektversion und `green`. Zwischen der bestätigten Drift und der Reparatur liest das Labor ausschließlich. Für dieselbe ConfigMap und UID muss die [numerische Objektversion](https://kubernetes.io/docs/reference/using-api/api-concepts/#resource-versions) seit G1 bei jedem Schritt strikt steigen, einschließlich der Patch-Antwort. Die Reihenfolge ist für diesen Ressourcentyp ab Kubernetes 1.35 verbindlich. G3 entsteht erst nach bestätigter Reparatur.
5. Die Git-Quelle hat 50 Sekunden für den Start, jeder Prüf-Pod 35 Sekunden für die Beobachtung. Für jede Revision gelten bis zu 300 Sekunden einschließlich Volume-Projektion und Argo-Abgleich, für die Reparatur 90 Sekunden. Die Beobachtung prüft etwa alle zwei Sekunden. Für spätere CI maximal 30 Minuten einschließlich Start und Bereinigung reservieren. Den Runner nur für geprüften Code einsetzen.

Die JSON-Ausgabe trennt `mode`, `phase` und `status`. Exit 2 bedeutet blockiert, Exit 1 unvollständig. Nur Exit 0 in **live** mit vier erfolgreichen Eingangsprüfungen, fünf passenden Ereignissen, `cluster_cleanup=confirmed` und `scratch_cleanup=confirmed` ist ein Live-Beleg. Die Vernichtung der umgebenden Wegwerf-VM ist zusätzlich durch den Betreiber nachzuweisen. Niemals einen fremden Kontext als Ausweichziel verwenden.

**Interviewfrage** – Weshalb genügt `Synced` nicht? Der Status kann noch zum letzten Abgleich gehören. Die Patch-Antwort beweist die Abweichung. Dieselbe UID, ein neuer Objektstand und eine spätere automatische Operation bei G2 belegen die Reparatur im isolierten Versuch. G3 belegt dagegen eine gezielte Änderung des Sollzustands. Die ConfigMap prüft weder Anwendungsverfügbarkeit noch einen Produktionsbetrieb.

[Argo CD · deklarative Konfiguration](https://argo-cd.readthedocs.io/en/stable/operator-manual/declarative-setup/) · [Self-heal und Intervalle](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) · [Kubernetes · ConfigMap-Projektion](https://kubernetes.io/docs/concepts/configuration/configmap/) · [Git · Smart HTTP](https://git-scm.com/docs/gitprotocol-http)
