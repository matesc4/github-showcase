[English](README.md) · **Deutsch**

# Linux & Platform Engineering

**[Interaktive Galerie öffnen](https://matesc4.github.io/github-showcase/?lang=de)** · [English gallery](https://matesc4.github.io/github-showcase/?lang=en) · [Testläufe](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml)

Wie erkenne ich, ob ein Dienst nach einer Änderung wieder zuverlässig antwortet? Die Beispiele verbinden Linux-Betrieb, Kubernetes und automatisierte Prüfungen. Die Browser-Demos arbeiten mit Testdaten. Die verlinkten Anleitungen führen zu Code und Tests.

## Sechs Einstiege

| Projekt oder Lab | Fragestellung | Ausprobieren |
| --- | --- | --- |
| **[Linux und systemd](https://github.com/matesc4/linux-service-reliability-lab/blob/main/README.de.md)** | Prozesswechsel, fehlerhafte Antworten und Startsperren unterscheiden. | [Demo öffnen](https://matesc4.github.io/github-showcase/projects/linux-service-reliability-lab/index.html?lang=de) · [ZIP](https://github.com/matesc4/linux-service-reliability-lab/archive/refs/heads/main.zip) |
| **[Kubernetes und Kustomize](11-incident-triage/kind-lab/README.md)** | Einen blockierten Rollout untersuchen und die Wiederherstellung des Deployments prüfen. | [Triage öffnen](https://matesc4.github.io/github-showcase/11-incident-triage/index.html?lang=de) |
| **[VM-Wartung](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/README.de.md)** | Sieben Regeln trennen konkrete Hindernisse von fehlenden Nachweisen. | [Demo öffnen](https://matesc4.github.io/github-showcase/projects/infrastructure-maintenance-preflight/index.html?lang=de) · [ZIP](https://github.com/matesc4/infrastructure-maintenance-preflight/archive/refs/heads/main.zip) |
| **[GPU-Kapazität](https://github.com/matesc4/gpu-capacity-admission-control/blob/main/README.de.md)** | Warum ein Auftrag trotz ausreichenden Speichers warten muss. | [Demo öffnen](https://matesc4.github.io/github-showcase/projects/gpu-capacity-admission-control/index.html?lang=de) · [ZIP](https://github.com/matesc4/gpu-capacity-admission-control/archive/refs/heads/main.zip) |
| **[Benchmark-Qualität](https://github.com/matesc4/benchmark-quality-telemetry/blob/main/README.de.md)** | Wie Aufwärmläufe und fehlende Messwerte die Rangfolge verändern. | [Demo öffnen](https://matesc4.github.io/github-showcase/projects/benchmark-quality-telemetry/index.html?lang=de) · [ZIP](https://github.com/matesc4/benchmark-quality-telemetry/archive/refs/heads/main.zip) |
| **[MCP mit Lesezugriff](https://github.com/matesc4/read-only-mcp-server/blob/main/README.de.md)** | Prüfen, ob ein abgewiesener Schreibversuch den Katalog unverändert lässt. | [Demo öffnen](https://matesc4.github.io/github-showcase/projects/read-only-mcp-server/index.html?lang=de) · [ZIP](https://github.com/matesc4/read-only-mcp-server/archive/refs/heads/main.zip) |

**Kubernetes im Testcluster.** Beim absichtlich blockierten Rollout blieben beide bisherigen Endpunkte bereit. Die HTTP-Prüfung lieferte vor der Änderung, während der Störung und nach dem Rollback jeweils `ready`. Diese drei Stichproben belegen keine durchgehende Verfügbarkeit. [Messwerte und Grenzen](11-incident-triage/kind-lab/README.md) · [Sicherheitsrichtlinie](SECURITY.md)

## Zwei Experimente zur Wiederherstellung

- **[GitOps mit Argo CD](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=de#gitops)** · Auf einem isolierten K3s-Knoten korrigierte Argo CD eine absichtliche Änderung an einer ConfigMap ohne neuen Commit. Ein weiterer Commit stellte danach den ursprünglichen Sollwert wieder her. [Code und Laufbeleg](11-incident-triage/argocd-lab/README.md)
- **[Prozess-Failover](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=de#failover)** · Wann erhält der Client nach dem Ausfall wieder eine gültige Antwort? Zehn Läufe auf einem Rechner, 320 Anfragen und je ein Fehler pro Lauf. [Versuchsaufbau und Messdaten](11-incident-triage/failover-lab/README.md)

## Vom Befund zur Kundenentscheidung

- [Linux-Supportfall](https://github.com/matesc4/linux-service-reliability-lab/blob/main/SUPPORT-CASE.de.md) · Welche Beobachtung verhindert die Freigabe und welche Daten braucht das Anwendungsteam? [Offline-Tests](https://github.com/matesc4/linux-service-reliability-lab/actions/workflows/ci.yml)
- [Wartungsentscheidung](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/SUPPORT-CASE.de.md) · Wann fehlt der Nachweis einer erfolgreichen Wiederherstellung? [Offline-Tests](https://github.com/matesc4/infrastructure-maintenance-preflight/actions/workflows/ci.yml)

## Weitere Übungen und Offline-Version

Die [Galerie](https://matesc4.github.io/github-showcase/?lang=de) enthält 21 Arbeitsproben auf Deutsch und Englisch. Zu den fünf eigenständigen Projekten kommen 16 Übungen. Die Kubernetes-Triage gehört zu diesen 16 und umfasst auch die beiden Experimente zur Wiederherstellung.

[Galerie und 16 Übungen als ZIP](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip) · Entpacke die Datei und öffne `index.html`. Die fünf Projekte oben lassen sich separat herunterladen. Die Lizenz dieses Repositories gilt nur für den Showcase.

## Vorher und nachher · lokale Bildvorbereitung

| Eingabe · 960 × 600 px | Ausgabe · 720 × 450 px |
| --- | --- |
| ![Testgerät mit erfundener Kennung](local-photo-prep/examples/eingabe.png) | ![Kleineres JPEG mit abgedeckter Kennung](local-photo-prep/examples/ausgabe.jpg) |

[Python-Werkzeug ausführen](local-photo-prep/README.md) oder [den Bildvergleich öffnen](https://matesc4.github.io/github-showcase/local-photo-prep/index.html?lang=de). Der Helfer deckt die Kennung vor dem Verkleinern ab. So fließen ihre Pixel nicht in das kleinere Bild ein.

## KI & Prüfung

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="tool-use-case-study/preview.de.svg" width="226" alt="Hat die KI die richtige Karte verschoben?">](tool-use-case-study/README.md) | **[Hat die KI die richtige Karte verschoben?](tool-use-case-study/README.md)**<br>Vier gleiche Antworten, vier Zustände. In zwei Fällen stimmt die Anzahl der erledigten Karten.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/tool-use-case-study/index.html?lang=de) |
| [<img src="document-review-demo/preview.de.svg" width="226" alt="Zwei Summen für einen Auftrag">](document-review-demo/README.md) | **[Zwei Summen für einen Auftrag](document-review-demo/README.md)**<br>Prüfe die Angabe von 1.480 € anhand von drei freigegebenen Positionen. Welche Zahl ändert sich?<br>[Demo öffnen](https://matesc4.github.io/github-showcase/document-review-demo/index.html?lang=de) |
| [<img src="05-gguf-metadata/preview.de.svg" width="226" alt="Einen GGUF-Kopf lesen">](05-gguf-metadata/README.md) | **[Einen GGUF-Kopf lesen](05-gguf-metadata/README.md)**<br>Prüfe drei Textfelder und null Tensoren. Was passiert, wenn das letzte Byte fehlt?<br>[Demo öffnen](https://matesc4.github.io/github-showcase/05-gguf-metadata/index.html?lang=de) |
| [<img src="11-incident-triage/preview.de.svg" width="226" alt="Cluster-Störung eingrenzen">](11-incident-triage/README.md) | **[Cluster-Störung eingrenzen](11-incident-triage/README.md)**<br>Vergleiche erfundene Kubernetes-Beobachtungen. Unterscheide alte Hinweise von einer aktuellen Störung. [Separates reproduzierbares kind-Lab](11-incident-triage/kind-lab/README.md).<br>[Demo öffnen](https://matesc4.github.io/github-showcase/11-incident-triage/index.html?lang=de) |
| [<img src="12-gguf-comparator/preview.de.svg" width="226" alt="GGUF-Metadaten vergleichen">](12-gguf-comparator/README.md) | **[GGUF-Metadaten vergleichen](12-gguf-comparator/README.md)**<br>Vergleiche Tokenizer- und Chat-Template-Metadaten getrennt. Fehlende Daten sind keine Übereinstimmung.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/12-gguf-comparator/index.html?lang=de) |
| [<img src="13-evidence-recovery/preview.de.svg" width="226" alt="Aufgabe fortsetzen und prüfen">](13-evidence-recovery/README.md) | **[Aufgabe fortsetzen und prüfen](13-evidence-recovery/README.md)**<br>Eine unterbrochene fiktive Aufgabe meldet Erfolg. Prüfe, ob die erwarteten Nachweise tatsächlich vorliegen.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/13-evidence-recovery/index.html?lang=de) |

## Zeitverhalten

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="01-late-responses/preview.de.svg" width="226" alt="Wenn die älteste Antwort zuletzt kommt">](01-late-responses/README.md) | **[Wenn die älteste Antwort zuletzt kommt](01-late-responses/README.md)**<br>Öffne A, B und wieder A. Eine Aufrufnummer hält die neue blaue Palette im Bild.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/01-late-responses/index.html?lang=de) |
| [<img src="02-save-while-typing/preview.de.svg" width="226" alt="Tippen während des Speicherns">](02-save-while-typing/README.md) | **[Tippen während des Speicherns](02-save-while-typing/README.md)**<br>Die Bestätigung gilt für Alpha. Beta muss als ungespeicherter Entwurf erhalten bleiben.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/02-save-while-typing/index.html?lang=de) |
| [<img src="03-copy-feedback/preview.de.svg" width="226" alt="Zwei Klicks, zwei Timer">](03-copy-feedback/README.md) | **[Zwei Klicks, zwei Timer](03-copy-feedback/README.md)**<br>Nach 1,5 Sekunden folgt der zweite Klick. Die zweite Meldung soll bis Sekunde 3,5 bleiben.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/03-copy-feedback/index.html?lang=de) |


## Bilder & Geometrie

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="local-photo-prep/examples/ausgabe.jpg" width="226" alt="Kennung vor dem Verkleinern abdecken">](local-photo-prep/README.md) | **[Kennung vor dem Verkleinern abdecken](local-photo-prep/README.md)**<br>Vergleiche das Testbild mit 960 × 600 Pixeln und das abgedeckte JPEG mit 720 × 450 Pixeln.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/local-photo-prep/index.html?lang=de) |
| [<img src="04-mesh-edges/preview.de.svg" width="226" alt="Welche Netzkanten sind fehlerhaft?">](04-mesh-edges/README.md) | **[Welche Netzkanten sind fehlerhaft?](04-mesh-edges/README.md)**<br>Entferne, verdopple oder drehe eine Fläche des Tetraeders um. Vergleiche die drei betroffenen Kanten.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/04-mesh-edges/index.html?lang=de) |


## Dateien & Daten

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="06-jsonl-check/preview.de.svg" width="226" alt="Gültige JSONL-Zeilen retten">](06-jsonl-check/README.md) | **[Gültige JSONL-Zeilen retten](06-jsonl-check/README.md)**<br>Behalte Zeile 1 und 4. Unterscheide einen Syntaxfehler von einem doppelten Schlüssel.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/06-jsonl-check/index.html?lang=de) |
| [<img src="07-zip-contents/preview.de.svg" width="226" alt="Eine Datei zu viel im ZIP">](07-zip-contents/README.md) | **[Eine Datei zu viel im ZIP](07-zip-contents/README.md)**<br>Ein lesbares Archiv kann eine Datei enthalten, die auf der Freigabeliste fehlt.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/07-zip-contents/index.html?lang=de) |
| [<img src="08-accent-search/preview.de.svg" width="226" alt="Café in Zeile 7 finden">](08-accent-search/README.md) | **[Café in Zeile 7 finden](08-accent-search/README.md)**<br>Suche mit „cafe #7“ auch nach „Café“. Zeile 70 soll dabei kein Treffer sein.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/08-accent-search/index.html?lang=de) |
| [<img src="09-write-conflicts/preview.de.svg" width="226" alt="Zwei Schreibzugriffe, eine Version">](09-write-conflicts/README.md) | **[Zwei Schreibzugriffe, eine Version](09-write-conflicts/README.md)**<br>Beide starten mit derselben Version. Der zweite Schreibversuch muss die erste Änderung erkennen.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/09-write-conflicts/index.html?lang=de) |
| [<img src="10-folder-inventory/preview.de.svg" width="226" alt="Dateien ohne Endlosschleife zählen">](10-folder-inventory/README.md) | **[Dateien ohne Endlosschleife zählen](10-folder-inventory/README.md)**<br>Zähle zwei Dateien, überspringe einen Rückverweis und prüfe, wann die Zählung unvollständig ist.<br>[Demo öffnen](https://matesc4.github.io/github-showcase/10-folder-inventory/index.html?lang=de) |

Die Vorschauen zeigen konkrete Testfälle. Die einzelnen Anleitungen erklären, wie du sie nachstellst, welches Ergebnis zu erwarten ist und wie weit die Prüfung reicht.

## Tests ausführen

Aus dem Hauptordner des Repositorys mit Node.js 24:

~~~sh
node --test "*/test.mjs"
node --test 11-incident-triage/kind-lab/test.mjs
~~~

Die Offline-Tests prüfen deterministische Logik und vereinfachte DOM-Modelle, nicht einen vollständig gerenderten Browser. Die Lab-Tests prüfen außerdem die Beleg-Auswertung und das Manifest, ohne einen Cluster anzulegen.

Für die Python-Beispiele Python 3.13 verwenden (wie in CI). Die Bildabhängigkeit nur bei Bedarf in einer temporären virtuellen Umgebung installieren; zuvor den [bekannten Pillow-Sicherheitshinweis](SECURITY.md) lesen:

~~~sh
python -m pip install --disable-pip-version-check --only-binary=:all: --no-deps -r local-photo-prep/requirements.txt
python -B -m unittest discover -s local-photo-prep -v
python -B -m unittest discover -s 09-write-conflicts -v
python -B -m unittest discover -s 10-folder-inventory -v
python -B -m unittest discover -s scripts -v
~~~

Der [GitHub-Actions-Workflow](.github/workflows/ci.yml) startet drei getrennte Jobs:

- **Offline demo tests**: Node.js-Logik und simulierte Seiten.
- **Local image helper tests**: Python-Bildvorbereitung, SQLite-Schreibkonflikte und begrenzte Ordnerinventur.
- **Disposable Kubernetes readiness and rollback**: Manifest- und Belegtests, danach das echte kind-Lab ausschließlich auf einem temporären GitHub-gehosteten Linux-Runner. Kein Produktionskontext, kein externes Deployment.

Der Workflow hat ausschließlich Repository-Leserechte und benötigt keine Repository-Secrets. [Verlauf](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml).

Die [Website](.github/workflows/pages.yml) wird separat gebaut. Der Build prüft die Dateiliste und die Prüfsummen der fünf eingebundenen Projektseiten. Nur der Veröffentlichungsschritt auf `main` erhält die für Pages nötigen Schreibrechte.

Die [Website-Tests](scripts/test_incident_labs.py) prüfen die beiden Labs offline und gleichen die Messwerte mit der Darstellung ab. Die Live-Versuche laufen dabei nicht erneut.

## Lizenz

Die [MIT-Lizenz](LICENSE) gilt für den eigenen Code, die Tests, Anleitungen, Illustrationen und erfundenen Beispieldaten in diesem Repository. Du darfst sie anpassen und auch kommerziell nutzen. Übernimm den Urheberrechts- und Erlaubnisvermerk in alle Kopien oder wesentlichen Teile. Für externe Abhängigkeiten wie Pillow gelten deren eigene Lizenzen.

Die eingebetteten [IBM-Plex-Schriften](fonts/PROVENANCE.txt) stehen unter der [SIL Open Font License 1.1](fonts/OFL.txt).
