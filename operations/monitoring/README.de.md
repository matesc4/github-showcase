# Linux-Monitoring · Ist das Gateway bereit?

[English](README.md)

Eine Bereitschaftsprüfung liefert HTTP 503. Eine Minute später fehlt die Messung. Nur für den ersten Zeitpunkt lässt sich sagen, dass das Gateway nicht bereit war.

**Lokale Praxis.** Beim Betrieb von OpenClaw unter Ubuntu in WSL2 erfasste ein systemd-Timer die HTTP-Bereitschaft, den Ressourcenverbrauch und Messlücken in JSONL-Dateien. Über den Textfile Collector von Node Exporter gelangten Metriken zu Prometheus und von dort ins Grafana-Dashboard.

**Öffentliche Arbeitsprobe.** Diese mit KI-Unterstützung erstellte Nachbildung spielt fünf erfundene Minuten aus [cycle.jsonl](cycle.jsonl) durch. Das Python-Skript [monitor.py](monitor.py) sendet keine Anfragen und liest keine Systemmetriken. Die Beispieldaten enthalten keine Betriebsprotokolle. Ablauf und Grenzwerte dienen der Demonstration. Daraus lassen sich weder Verfügbarkeitswerte noch reale Störungsursachen ableiten.

## Offline ausprobieren

Im Verzeichnis der Arbeitsprobe genügt Python ab Version 3.9 mit der Standardbibliothek.

```sh
python -B monitor.py --minute 1
python -B monitor.py --minute 2
python -B monitor.py --minute 3
python -B -m unittest
```

Die ersten drei Befehle geben Metriken im Prometheus-Textformat aus. Alle Namen beginnen mit `lab_gateway_`.

| Minute | Simulierte Antwort | `observed` | `ready` | Nächster Prüfschritt |
| --- | --- | --- | --- | --- |
| 0 | 200 | 1 | 1 | Vor der Freigabe den Inhalt der Anwendungsantwort prüfen. |
| 1 | 503 | 1 | 0 | Gateway-Protokoll und abhängige Dienste prüfen. |
| 2 | fehlt | 0 | entfällt | Prüfroutine und letzte Ausführungen untersuchen. |
| 3–4 | 200 | 1 | 1 | Erholung mit einer weiteren Anfrage bestätigen. |

Nach einem Timer-Stopp kann die letzte Datei lesbar bleiben. Deshalb enthält jeder Export den Zeitstempel `export_timestamp_seconds`. Das Dashboard auf [Deutsch](grafana.de.json) und [Englisch](grafana.json) zeigt das Alter des Exports und begrenzt beide Statusanzeigen auf Werte zwischen 0 und 90 Sekunden Alter. Fehlen die Zeitreihen ganz, lohnt sich auch ein Blick auf das Prometheus-Abfrageziel. Bei einer Messlücke bleiben sowohl ein Fehler der Prüfroutine als auch ein unerreichbarer Dienst möglich.

Die Offline-Tests prüfen die Eingabedaten, Metriken und den atomaren Dateiaustausch. Sie stellen außerdem sicher, dass beide Dashboard-Dateien bis auf Übersetzungen und die jeweilige UID übereinstimmen.

## Integrationstest unter Linux

[integration.py](integration.py) benötigt eine aktive systemd-Benutzersitzung mit `XDG_RUNTIME_DIR`, `/usr/bin/python3` ab Version 3.9 sowie `prometheus` und `node_exporter` oder `prometheus-node-exporter` im `PATH`. Grafana wird unter `/usr/share/grafana` erwartet. Bei einem entpackten Programmpaket `GRAFANA_HOME` auf das Verzeichnis mit `bin/grafana`, `conf` und `public` setzen.

```sh
python3 -B integration.py
```

Der Test startet eigene Instanzen auf freien Ports an `127.0.0.1`. Node Exporter verwendet nur den Textfile Collector. Prometheus liest ihn im Sekundentakt aus. Der Test kopiert die Units unter zufälligen Namen ins Laufzeitverzeichnis, passt die beiden Pfade im Dienst an und wartet bis zum nächsten Minutenwechsel. Anschließend stoppt er den Timer und spielt die Minuten 1 bis 3 gezielt ein. Er aktiviert keine Units dauerhaft, benötigt keine Administratorrechte und entfernt seine Prozesse und Dateien beim Beenden.

Der Test importiert beide JSON-Dateien über die Grafana-API, liest die gespeicherten Abfragen zurück und vergleicht die Prometheus-Ergebnisse und die von Grafana gelieferten Paneldaten mit den erwarteten Werten. Die Tabelle oben beschreibt die Antwortfälle. Bei einem erfolgreichen Export bleiben nach genau 90 Sekunden beide Statuswerte sichtbar. Nach 91 Sekunden und bei einem Zeitstempel in der Zukunft fehlen beide. Das Alter bleibt jeweils ablesbar. Der Test setzt dazu Abfragezeitpunkte und einen simulierten Exportzeitstempel. Die Systemuhr bleibt unverändert.

Geprüft mit Ubuntu 26.04 unter WSL2, systemd 259, Python 3.14, Node Exporter 1.10.2, Prometheus 2.53.5 und Grafana OSS 13.4.1. Ein erfolgreicher Lauf endet mit `PASS`. Die Darstellung im Browser ist eine separate Sichtprüfung.

## Manuell im eigenen Linux-Labor einrichten

1. [monitor.py](monitor.py) und die Beispieldaten gemeinsam unter `~/.local/share/lab-gateway/` ablegen. [Service](lab-gateway.service) und [Timer](lab-gateway.timer) nach `~/.config/systemd/user/` kopieren.
2. `systemctl --user daemon-reload` und `systemctl --user start lab-gateway.timer` ausführen. Die aktuelle Unix-Minute modulo fünf bestimmt den Eintrag. Versäumte Messungen bleiben offen.
3. Für einen Node Exporter unter demselben Benutzerkonto im Labor `--collector.textfile.directory` auf `$XDG_RUNTIME_DIR/lab-gateway` setzen. Das Skript ersetzt `lab_gateway.prom` atomar. Nach dem ersten Lauf das Verzeichnis prüfen. Für Prometheus 15 Sekunden Abfrageintervall und synchronisierte Uhren vorsehen.
4. [grafana.de.json](grafana.de.json) oder [grafana.json](grafana.json) in Grafana importieren und die Prometheus-Datenquelle auswählen. Mit `systemctl --user stop lab-gateway.timer` den Timer stoppen und das zunehmende Alter des Exports beobachten. Anschließend die erzeugte Beispieldatei entfernen.
