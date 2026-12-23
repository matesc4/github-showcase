[English](README.md) · **Deutsch**

# Software zum Nachprüfen

Eine Antwort kommt zu spät, eine Summe klingt plausibel, eine KI meldet „Erledigt“. In 16 kleinen Experimenten kannst du selbst prüfen, ob das Ergebnis stimmt. Alle Daten sind erfunden.

**[Alle 16 Demos als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Alle Demos laufen offline. Die [Galerie](index.html?lang=de) und einzelne HTML-Dateien zeigen auf GitHub den Quelltext.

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

Jede Arbeitsprobe enthält einen Test für ihre interaktive Seite. Mit Node.js ab Version 22 kannst du sie im Hauptordner gemeinsam ausführen.

~~~sh
node --test "*/test.mjs"
~~~

Die Tests verwenden eine vereinfachte Nachbildung der Seite. Die Anleitungen für die Python-Beispiele enthalten zusätzliche Tests.

Der GitHub-Actions-Workflow startet die Node-Demotests und die Tests des Python-Bildhelfers in getrennten Jobs. Er verwendet nur Leserechte und führt kein Deployment durch.

## Lizenz

Die [MIT-Lizenz](LICENSE) gilt für den eigenen Code, die Tests, Anleitungen, Illustrationen und erfundenen Beispieldaten in diesem Repository. Du darfst sie anpassen und auch kommerziell nutzen. Übernimm den Urheberrechts- und Erlaubnisvermerk in alle Kopien oder wesentlichen Teile. Für externe Abhängigkeiten wie Pillow gelten deren eigene Lizenzen.
