# Linux-Monitoring · Ist das Gateway bereit?

[English](README.md)

Eine Bereitschaftsprüfung liefert HTTP 503. Eine Minute später fehlt die Messung. Nur für den ersten Zeitpunkt lässt sich sagen, dass das Gateway nicht bereit war.

**Lokale Praxis.** Beim Betrieb von OpenClaw unter Ubuntu in WSL2 erfasste ein systemd-Timer die HTTP-Bereitschaft, den Ressourcenverbrauch und Messlücken in JSONL-Dateien. Über den Textfile Collector von Node Exporter gelangten Metriken zu Prometheus und von dort ins Grafana-Dashboard.

**Öffentliche Arbeitsprobe.** Diese mit KI-Unterstützung erstellte Nachbildung spielt fünf erfundene Minuten aus [cycle.jsonl](cycle.jsonl) durch. Sie sendet keine Anfragen, liest keine Systemmetriken und enthält keine Betriebsprotokolle. Ablauf und Grenzwerte dienen der Demonstration. Daraus lassen sich weder Verfügbarkeitswerte noch reale Störungsursachen ableiten.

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

Nach einem Timer-Stopp kann die letzte Datei lesbar bleiben. Deshalb enthält jeder Export den Zeitstempel `export_timestamp_seconds`. Das [Dashboard](grafana.json) zeigt das Alter des Exports und begrenzt beide Statusanzeigen auf Werte zwischen 0 und 90 Sekunden Alter. Fehlen die Zeitreihen ganz, lohnt sich auch ein Blick auf das Prometheus-Abfrageziel. Bei einer Messlücke bleiben sowohl ein Fehler der Prüfroutine als auch ein unerreichbarer Dienst möglich.

## Optionaler Linux-Versuch

1. [monitor.py](monitor.py) und die Beispieldaten gemeinsam unter `~/.local/share/lab-gateway/` ablegen. [Service](lab-gateway.service) und [Timer](lab-gateway.timer) nach `~/.config/systemd/user/` kopieren.
2. `systemctl --user daemon-reload` und `systemctl --user start lab-gateway.timer` ausführen. Die aktuelle Unix-Minute modulo fünf bestimmt den Eintrag. Versäumte Messungen bleiben offen.
3. Für einen Node Exporter unter demselben Benutzerkonto im Labor `--collector.textfile.directory` auf `$XDG_RUNTIME_DIR/lab-gateway` setzen. Das Skript ersetzt `lab_gateway.prom` atomar. Nach dem ersten Lauf das Verzeichnis prüfen. Für Prometheus 15 Sekunden Abfrageintervall und synchronisierte Uhren vorsehen.
4. Die JSON-Datei in Grafana importieren und die Prometheus-Datenquelle auswählen. Mit `systemctl --user stop lab-gateway.timer` den Timer stoppen und das zunehmende Alter des Exports beobachten. Anschließend die erzeugte Beispieldatei entfernen.

Die Tests prüfen Eingabedaten, Metriken, Dateiaustausch und Abfragetexte im Dashboard. Die Ausführung von PromQL, der Grafana-Import und der Betrieb der systemd-Units erfordern einen getrennten Integrationstest.
