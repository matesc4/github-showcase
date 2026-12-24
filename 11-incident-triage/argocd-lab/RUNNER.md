**Deutsch** · [English](RUNNER.en.md) · [Versuchsablauf](README.md)

# Ausführungsumgebung für den Clusterlauf

**Vorgaben für kind.** Der [bestätigte K3s-Lauf](k3s-vm/QUELLEN.md) verwendet einen eigenen Gastadapter. Der [Adapter](runner.py) ist ausschließlich für eine vom Betreiber vorab geprüfte Einweg-VM gedacht. Die VM, die Offline-Images und die Bestätigung ihrer Vernichtung sind nicht Bestandteil des Quellcodes. Der Adapter installiert nichts auf einem Arbeitsplatz. Fehlt die Gastbestätigung, endet `python -B lab.py live` vor dem ersten Clusterzugriff mit Status `blocked` und Exitcode 2. Erst im Cluster feststellbare Mängel wie fehlende CRI-Digests oder unwirksame Eingangsregeln führen nach dem Bereinigungsversuch zu Exitcode 1.

## Was die VM garantieren muss

Ein vertrauenswürdiger Supervisor startet genau eine geprüfte Quellfassung unter einem lokalen, unprivilegierten Benutzer in einer frischen Linux-VM (x86_64, Python 3.13, Git ab 2.40). Zugriff auf den lokalen Docker-Daemon verleiht praktisch Root-Rechte im Gast. Deshalb weder Host-Socket noch freigegebene Verzeichnisse, Cloud-Metadaten, Benutzerprofile, Repository-Secrets, unkontrollierte Pull Requests oder echte Netzanbindung in den Gast reichen. Keine Schnittstelle zum Unternehmensnetz oder Internet. Die VM selbst muss diese Grenze auch bei einem Fehler im Lab durchsetzen.

- 2 bis 4 vCPU, 4 bis 8 GiB zugewiesener RAM, 8 bis 32 GiB begrenzter Gesamtspeicher. Genügend freien Platz für die vorab geladenen Images und deren Entpacken nachweisen. Leere Docker-Engine bis auf verifizierte Images und vorab angelegte Netze. Keine Volumes oder laufenden bzw. gestoppten Container.
- Lokaler Docker-Socket `/run/docker.sock`. Die leere interne Bridge `kind` mit Interfacename `labkind0` muss bereits vorhanden sein. Erlaubt sind außerdem `lo` und optional `docker0`. Nur private IPv4-Netze innerhalb des Gasts. Keine Host-Mounts vom echten Rechner. Die kind-API ist an `127.0.0.1` im Gast gebunden. Die [Netzregeln](https://kubernetes.io/docs/concepts/services-networking/network-policies/) müssen wirksam sein. Vier aktive Eingangsproben ergänzen die Zusicherung des Betreibers.
- Zeitfenster ab Boot. In den ersten 120 Sekunden müssen die Herkunftsprüfungen abgeschlossen sein. Danach höchstens 1.500 Sekunden für Befehle im Versuch und 150 Sekunden für die Clusterbereinigung. Der Supervisor beendet und vernichtet die VM spätestens bei Sekunde 1.800, auch bei Absturz oder Hänger. Die Einzelgrenzen sind Obergrenzen. Der gesamte Versuch kann früher abbrechen.

## Vorab geprüfte Eingaben

Alle Laufdateien werden vorab im Gast bereitgestellt. Normale Dateien mit root als Eigentümer, ohne Symlinks und ohne Schreibrechte für Gruppe oder andere. Das gilt auch für die Verzeichniskette. `/opt/portfolio-lab` enthält folgende Dateien.

| Datei | Herkunft und Kontrolle |
|---|---|
| `kind`, `kubectl` | [kind v0.33.0](https://github.com/kubernetes-sigs/kind/releases/tag/v0.33.0) und [kubectl v1.37.0](https://dl.k8s.io/release/v1.37.0/bin/linux/amd64/kubectl.sha256), Linux amd64. SHA-256 im Adapter festgelegt. Das dort fixierte kind-Knotenimage muss mit Digest bereits lokal auflösbar sein. |
| `core-install.yaml` | Unveränderte [Argo CD Core v3.6.7](https://github.com/argoproj/argo-cd/blob/803c55c4f03d8800ec228b9c24dd302c23df2ec1/manifests/core-install.yaml)-Datei. Nach SHA-Prüfung werden ausschließlich die sechs Imageverweise und Pull-Regeln für die Offline-Images angepasst. |
| `argo.tar`, `redis.tar` | Vertrauenswürdig exportierte Imagearchive für Argo CD 3.6.7 und Redis 8.10.1-alpine. Jeder im Ticket zugelassene Repo-Digest muss nach dem Import im Node über CRI nachgewiesen sein. |
| `source.tar` | Intern geprüftes Linux-amd64-Image mit `/usr/bin/python3`, `/usr/bin/git`, benötigten Git-Unterprogrammen und Standardbibliothek. Muss als UID/GID 10001 ohne beschreibbares Root-Dateisystem und ohne Netzinstallation laufen. Nur `/tmp` des Git-Pods ist als begrenztes Arbeitsvolume vorgesehen. |

Der Supervisor stellt `/run/portfolio-lab.json` als root-geschützte JSON-Datei unter 8 KiB bereit. Das ist eine lokale Vertrauensannahme. Der Gast kann Isolation, Herkunft, Plattenlimit und externe Vernichtung nicht selbst beweisen. Keine Werte auf einem Arbeitsplatz erfinden oder aus ungeprüften Eingaben freigeben.

| Feld | Inhalt |
|---|---|
| `version`, `boot_id` | Zahl 1 und exakte aktuelle Gast-Boot-ID |
| `disposable`, `exclusive`, `offline`, `policy_enforced` | Jeweils der boolesche Wert `true` nach Prüfung durch den Supervisor |
| `disk_cap_gib`, `destroy_at_uptime_s` | Tatsächlich begrenzter Speicher in GiB und Zahl 1800 |
| `sha256` | Objekt mit `docker` und `git` für die Dateien in `/usr/bin` und den drei Archivnamen einschließlich `.tar`. Je 64 kleine Hex-Zeichen der freigegebenen Dateiprüfsummen. |
| `images` | Objekt mit `argo`, `redis` und `source`. Jeweils der vollständige Repo-Name aus `IMAGES` in [runner.py](runner.py), gefolgt von `@sha256:` und 64 kleinen Hex-Zeichen. Image-Digest und Prüfsumme der Archivdatei sind getrennte Werte. |

## Nachweis und Fehlerfall

Der erste zugelassene Lauf reserviert die VM atomar. Die leere Markierung `/tmp/.portfolio-lab-started` bleibt absichtlich bis zur Vernichtung der VM bestehen. Keine Wiederverwendung. Der Adapter verwendet nur seine neue Kubeconfig mit explizitem Kontext und prüft Node-Label, Name und Image-ID. Argo CD Core erhält weitergehende Rechte im Wegwerfcluster. Eine Begrenzung des AppProject ersetzt diese Sicherheitsgrenze nicht.

Zum Abschluss wird nur der zugeordnete kind-Cluster gelöscht. Unklare Zugehörigkeit sperrt gezieltes Löschen. Docker-Container, Volumes, Clusterliste, Bridge-Endpunkte und temporäres Verzeichnis werden nachgeprüft. `cluster_cleanup` und `scratch_cleanup` müssen `confirmed` sein. `vm_disposal` bleibt im Gast immer `external_confirmation_required`. Der Supervisor muss zum selben Lauf die VM-Vernichtung separat bestätigen. Bis dahin und bei fehlender Ausgabe gilt der Gesamtnachweis als unvollständig. Keine Kubeconfig, Tickets, Rohlogs oder Imagearchive als Ergebnis exportieren.
