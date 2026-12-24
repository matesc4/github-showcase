[English](README.md) · **Deutsch**

# Cloud & Platform Engineering · 21 Arbeitsproben

**16 Offline-Demos und 5 eigenständige Projekte · Deutsch und Englisch.** Mit reproduzierbaren Tests und erfundenen Daten lassen sich Linux-Dienste, Kubernetes-Rollbacks und lokale KI-Werkzeuge untersuchen.

## Einstieg

| Arbeitsprobe | Was sie zeigt |
| --- | --- |
| **[Linux-Dienst nach einem Ausfall prüfen](https://github.com/matesc4/linux-service-reliability-lab/blob/main/README.de.md)** | systemd meldet den Dienst als aktiv. Eine neue Anfrage zeigt, ob der Prozess korrekt antwortet oder veraltete Daten liefert. |
| **[Kubernetes-Lab zu Readiness und Rollback](11-incident-triage/kind-lab/README.md)** | Was passiert, wenn neue Pods die Readiness-Prüfung nicht bestehen? In einem temporären Kubernetes-Cluster mit `kind` lässt sich prüfen, welche Endpunkte bereit bleiben und ob der Rollback gelingt. |
| **[VM-Wartung planen](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/README.de.md)** | 35 Minuten Wartungszeit, 30 Minuten für das Update und 15 für den Rollback. Der Offline-Check zeigt, warum die Freigabe scheitert. |

Beim [CI-Lauf vom 23. Dezember 2026](https://github.com/matesc4/github-showcase/actions/runs/51333254262) waren alle drei Jobs erfolgreich. Als der Rollout stockte, waren die beiden ursprünglichen Endpunkte weiterhin bereit. Die HTTP-Prüfung gelang vor der Änderung, während des Stillstands und nach dem Rollback. [Ergebnisse und Grenzen](11-incident-triage/kind-lab/README.md) · [Aktuelle Läufe](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml) · [Sicherheitsrichtlinie](SECURITY.md)

Das Linux-Lab bietet feste Testfälle und einen optionalen Lauf mit systemd in einer isolierten Linux-Umgebung. Im [Kubernetes-CI-Lauf](https://github.com/matesc4/github-showcase/actions/runs/51543762692) läuft ein Testdienst in einem temporären `kind`-Cluster. Wartungsplanung, GPU-Warteschlange und Benchmark-Auswertung verwenden synthetische Daten. Alle Browser-Demos laufen offline. Die Beispiele enthalten keine Kunden- oder Arbeitgeberdaten und belegen keinen produktiven OpenShift-Betrieb.

## Zwei Supportfälle · Dezember 2026

- **[Dienst aktiv, Antwort falsch](https://github.com/matesc4/linux-service-reliability-lab/blob/main/SUPPORT-CASE.de.md)** · Warum der Vorfall offen bleibt, was ich dem Kunden mitteile und welche Belege das Anwendungsteam braucht. [Linux-Tests](https://github.com/matesc4/linux-service-reliability-lab/actions/runs/51546706974)
- **[35 Minuten bis zum Ende der Wartung](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/SUPPORT-CASE.de.md)** · Warum ich das Update verschiebe und wie ein fehlender Restore-Nachweis die Entscheidung verändert. [Wartungstests](https://github.com/matesc4/infrastructure-maintenance-preflight/actions/runs/51546730377)

Die Fälle gehören zu den beiden verlinkten Projekten. Ihre automatisierten Tests laufen offline mit Beispieldaten.

## Fünf eigenständige Projekte

Jedes Projekt hat ein eigenes Repository mit zweisprachiger Anleitung, Offline-Ansicht und Tests. Die Lizenz dieses Repositories gilt nur für den Showcase.

| Projekt | Was du prüfen kannst | Download |
| --- | --- | --- |
| **[Linux-Dienste mit systemd](https://github.com/matesc4/linux-service-reliability-lab/blob/main/README.de.md)** | Der Dienst ist nach dem Neustart aktiv. Beantwortet er eine neue Anfrage korrekt? | [ZIP](https://github.com/matesc4/linux-service-reliability-lab/archive/refs/heads/main.zip) |
| **[VM-Wartungscheck](https://github.com/matesc4/infrastructure-maintenance-preflight/blob/main/README.de.md)** | Ein Update dauert 30 Minuten. Reichen die übrigen 5 Minuten für einen Rollback von 15 Minuten? | [ZIP](https://github.com/matesc4/infrastructure-maintenance-preflight/archive/refs/heads/main.zip) |
| **[GPU-Warteschlange](https://github.com/matesc4/gpu-capacity-admission-control/blob/main/README.de.md)** | Warum wartet ein Auftrag mit 4 GiB, obwohl 8 GiB frei sind? Verfolge die Warteschlange bis zur Speicherfreigabe. | [ZIP](https://github.com/matesc4/gpu-capacity-admission-control/archive/refs/heads/main.zip) |
| **[Benchmark-Auswertung](https://github.com/matesc4/benchmark-quality-telemetry/blob/main/README.de.md)** | Vergleiche zwei Modelle mit und ohne Aufwärmrunden. Welches liegt jeweils vorn? | [ZIP](https://github.com/matesc4/benchmark-quality-telemetry/archive/refs/heads/main.zip) |
| **[MCP-Server mit Lesezugriff](https://github.com/matesc4/read-only-mcp-server/blob/main/README.de.md)** | Durchsuche einen fiktiven Katalog und prüfe, ob Eintrag und Datei nach einem abgelehnten Schreibversuch unverändert sind. | [ZIP](https://github.com/matesc4/read-only-mcp-server/archive/refs/heads/main.zip) |

## 16 Offline-Demos

**[16 Demos und die Galerie herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das ZIP, öffne die oberste `index.html` und wähle **DE**. Die [Galerie](index.html?lang=de) zeigt alle 21 Arbeitsproben. Die fünf Projekte oben sind auf GitHub verlinkt und separat herunterladbar. GitHub zeigt bei HTML-Dateien den Quelltext.

## Vorher und nachher · lokale Bildvorbereitung

| Eingabe · 960 × 600 px | Ausgabe · 720 × 450 px |
| --- | --- |
| ![Testgerät mit erfundener Kennung](local-photo-prep/examples/eingabe.png) | ![Kleineres JPEG mit abgedeckter Kennung](local-photo-prep/examples/ausgabe.jpg) |

[Python-Werkzeug ausführen](local-photo-prep/README.md) oder [den Quelltext des Vergleichs ansehen](local-photo-prep/index.html?lang=de). Der Helfer deckt die Kennung vor dem Verkleinern ab. So fließen ihre Pixel nicht in das kleinere Bild ein.

## KI & Prüfung

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="tool-use-case-study/preview.de.svg" width="226" alt="Hat die KI die richtige Karte verschoben?">](tool-use-case-study/README.md) | **[Hat die KI die richtige Karte verschoben?](tool-use-case-study/README.md)**<br>Vier gleiche Antworten, vier Zustände. In zwei Fällen stimmt die Anzahl der erledigten Karten.<br>[Demo-Quelltext](tool-use-case-study/index.html?lang=de) |
| [<img src="document-review-demo/preview.de.svg" width="226" alt="Zwei Summen für einen Auftrag">](document-review-demo/README.md) | **[Zwei Summen für einen Auftrag](document-review-demo/README.md)**<br>Prüfe die Angabe von 1.480 € anhand von drei freigegebenen Positionen. Welche Zahl ändert sich?<br>[Demo-Quelltext](document-review-demo/index.html?lang=de) |
| [<img src="05-gguf-metadata/preview.de.svg" width="226" alt="Einen GGUF-Kopf lesen">](05-gguf-metadata/README.md) | **[Einen GGUF-Kopf lesen](05-gguf-metadata/README.md)**<br>Prüfe drei Textfelder und null Tensoren. Was passiert, wenn das letzte Byte fehlt?<br>[Demo-Quelltext](05-gguf-metadata/index.html?lang=de) |
| [<img src="11-incident-triage/preview.de.svg" width="226" alt="Cluster-Störung eingrenzen">](11-incident-triage/README.md) | **[Cluster-Störung eingrenzen](11-incident-triage/README.md)**<br>Vergleiche erfundene Kubernetes-Beobachtungen. Unterscheide alte Hinweise von einer aktuellen Störung. [Separates reproduzierbares kind-Lab](11-incident-triage/kind-lab/README.md).<br>[Demo-Quelltext](11-incident-triage/index.html?lang=de) |
| [<img src="12-gguf-comparator/preview.de.svg" width="226" alt="GGUF-Metadaten vergleichen">](12-gguf-comparator/README.md) | **[GGUF-Metadaten vergleichen](12-gguf-comparator/README.md)**<br>Vergleiche Tokenizer- und Chat-Template-Metadaten getrennt. Fehlende Daten sind keine Übereinstimmung.<br>[Demo-Quelltext](12-gguf-comparator/index.html?lang=de) |
| [<img src="13-evidence-recovery/preview.de.svg" width="226" alt="Aufgabe fortsetzen und prüfen">](13-evidence-recovery/README.md) | **[Aufgabe fortsetzen und prüfen](13-evidence-recovery/README.md)**<br>Eine unterbrochene fiktive Aufgabe meldet Erfolg. Prüfe, ob die erwarteten Nachweise tatsächlich vorliegen.<br>[Demo-Quelltext](13-evidence-recovery/index.html?lang=de) |

## Zeitverhalten

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="01-late-responses/preview.de.svg" width="226" alt="Wenn die älteste Antwort zuletzt kommt">](01-late-responses/README.md) | **[Wenn die älteste Antwort zuletzt kommt](01-late-responses/README.md)**<br>Öffne A, B und wieder A. Eine Aufrufnummer hält die neue blaue Palette im Bild.<br>[Demo-Quelltext](01-late-responses/index.html?lang=de) |
| [<img src="02-save-while-typing/preview.de.svg" width="226" alt="Tippen während des Speicherns">](02-save-while-typing/README.md) | **[Tippen während des Speicherns](02-save-while-typing/README.md)**<br>Die Bestätigung gilt für Alpha. Beta muss als ungespeicherter Entwurf erhalten bleiben.<br>[Demo-Quelltext](02-save-while-typing/index.html?lang=de) |
| [<img src="03-copy-feedback/preview.de.svg" width="226" alt="Zwei Klicks, zwei Timer">](03-copy-feedback/README.md) | **[Zwei Klicks, zwei Timer](03-copy-feedback/README.md)**<br>Nach 1,5 Sekunden folgt der zweite Klick. Die zweite Meldung soll bis Sekunde 3,5 bleiben.<br>[Demo-Quelltext](03-copy-feedback/index.html?lang=de) |


## Bilder & Geometrie

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="local-photo-prep/examples/ausgabe.jpg" width="226" alt="Kennung vor dem Verkleinern abdecken">](local-photo-prep/README.md) | **[Kennung vor dem Verkleinern abdecken](local-photo-prep/README.md)**<br>Vergleiche das Testbild mit 960 × 600 Pixeln und das abgedeckte JPEG mit 720 × 450 Pixeln.<br>[Demo-Quelltext](local-photo-prep/index.html?lang=de) |
| [<img src="04-mesh-edges/preview.de.svg" width="226" alt="Welche Netzkanten sind fehlerhaft?">](04-mesh-edges/README.md) | **[Welche Netzkanten sind fehlerhaft?](04-mesh-edges/README.md)**<br>Entferne, verdopple oder drehe eine Fläche des Tetraeders um. Vergleiche die drei betroffenen Kanten.<br>[Demo-Quelltext](04-mesh-edges/index.html?lang=de) |


## Dateien & Daten

| Vorschau | Selbst ausprobieren |
| --- | --- |
| [<img src="06-jsonl-check/preview.de.svg" width="226" alt="Gültige JSONL-Zeilen retten">](06-jsonl-check/README.md) | **[Gültige JSONL-Zeilen retten](06-jsonl-check/README.md)**<br>Behalte Zeile 1 und 4. Unterscheide einen Syntaxfehler von einem doppelten Schlüssel.<br>[Demo-Quelltext](06-jsonl-check/index.html?lang=de) |
| [<img src="07-zip-contents/preview.de.svg" width="226" alt="Eine Datei zu viel im ZIP">](07-zip-contents/README.md) | **[Eine Datei zu viel im ZIP](07-zip-contents/README.md)**<br>Ein lesbares Archiv kann eine Datei enthalten, die auf der Freigabeliste fehlt.<br>[Demo-Quelltext](07-zip-contents/index.html?lang=de) |
| [<img src="08-accent-search/preview.de.svg" width="226" alt="Café in Zeile 7 finden">](08-accent-search/README.md) | **[Café in Zeile 7 finden](08-accent-search/README.md)**<br>Suche mit „cafe #7“ auch nach „Café“. Zeile 70 soll dabei kein Treffer sein.<br>[Demo-Quelltext](08-accent-search/index.html?lang=de) |
| [<img src="09-write-conflicts/preview.de.svg" width="226" alt="Zwei Schreibzugriffe, eine Version">](09-write-conflicts/README.md) | **[Zwei Schreibzugriffe, eine Version](09-write-conflicts/README.md)**<br>Beide starten mit derselben Version. Der zweite Schreibversuch muss die erste Änderung erkennen.<br>[Demo-Quelltext](09-write-conflicts/index.html?lang=de) |
| [<img src="10-folder-inventory/preview.de.svg" width="226" alt="Dateien ohne Endlosschleife zählen">](10-folder-inventory/README.md) | **[Dateien ohne Endlosschleife zählen](10-folder-inventory/README.md)**<br>Zähle zwei Dateien, überspringe einen Rückverweis und prüfe, wann die Zählung unvollständig ist.<br>[Demo-Quelltext](10-folder-inventory/index.html?lang=de) |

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
~~~

Der [GitHub-Actions-Workflow](.github/workflows/ci.yml) startet drei getrennte Jobs:

- **Offline demo tests**: Node.js-Logik und simulierte Seiten.
- **Local image helper tests**: Python-Bildvorbereitung, SQLite-Schreibkonflikte und begrenzte Ordnerinventur.
- **Disposable Kubernetes readiness and rollback**: Manifest- und Belegtests, danach das echte kind-Lab ausschließlich auf einem temporären GitHub-gehosteten Linux-Runner. Kein Produktionskontext, kein externes Deployment.

Der Workflow hat ausschließlich Repository-Leserechte und benötigt keine Repository-Secrets. [Verlauf](https://github.com/matesc4/github-showcase/actions/workflows/ci.yml) · [Verifizierter Lauf vom 23. Dezember 2026](https://github.com/matesc4/github-showcase/actions/runs/51333254262).

## Lizenz

Die [MIT-Lizenz](LICENSE) gilt für den eigenen Code, die Tests, Anleitungen, Illustrationen und erfundenen Beispieldaten in diesem Repository. Du darfst sie anpassen und auch kommerziell nutzen. Übernimm den Urheberrechts- und Erlaubnisvermerk in alle Kopien oder wesentlichen Teile. Für externe Abhängigkeiten wie Pillow gelten deren eigene Lizenzen.
