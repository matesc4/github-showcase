# Einen Modellvergleich nach 101 Antworten fortsetzen

[English](README.md)

**Darf der nächste Aufruf schon starten?** Erst wenn die 101 gespeicherten Antworten noch mit dem gesicherten Stand übereinstimmen. Eine neu erzeugte Antwort könnte einen Datenverlust verdecken, selbst wenn am Ende die Anzahl stimmt.

## Was in der Praxis passiert ist

Bei einem privaten Modellvergleich brach ein Lauf ab, weil beim Erfassen von Werkzeugergebnissen ein Fehler auftrat. Nach der Korrektur erreichte derselbe Lauf 160 eindeutige Antworten von vier Modellen, darunter 40 Aufwärmrunden. Alle 101 ursprünglichen Prüfsummen stimmten mit den Enddaten überein. Ob die Antworten fachlich richtig waren, muss gesondert geprüft werden.

## Das synthetische Beispiel ausführen

Code, Tests und Dokumentation sind mit KI-Unterstützung entstanden. Das Beispiel übernimmt aus dem Praxisfall nur die Gesamtzahlen. Antworten und Zeitwerte sind frei erfunden. Es läuft offline mit der Standardbibliothek von Python ab Version 3.10 und braucht weder private Daten noch ein Modell. In diesem Verzeichnis ausführen.

```sh
python -B recovery.py
python -B -m unittest
```

```text
Synthetic run | checkpoint 101/160
Added 59 | retry added 0 | unchanged 101
Verified 160/160 | synthetic latency excludes warm-ups
Model   Warm-ups   Measured   Median (ms)
A             10         30          82.0
B             10         30          92.0
C             10         30         102.0
D             10         30         112.0
```

Beim ersten Wiederanlauf kommen 59 Antworten hinzu, beim zweiten keine. Pro Modell legt das Beispiel zehn Aufwärmrunden mit jeweils 300 ms Zuschlag fest. In den Median gehen nur die 30 anschließenden Messwerte ein. Daraus lässt sich keine Rangfolge realer Modelle ableiten.

## Fehler gezielt auslösen

Jeder Befehl startet mit einer eigenen SQLite-Datenbank im Arbeitsspeicher. In allen drei Fällen stoppt das Programm mit Rückgabecode 1, bevor es Antworten ergänzt.

| Befehl | Grund für den Stopp |
| --- | --- |
| `python -B recovery.py --fault changed` | Ein Zeitwert hat sich bei gleicher Zeilenzahl geändert. |
| `python -B recovery.py --fault missing` | Eine ursprüngliche Antwort fehlt. |
| `python -B recovery.py --fault unexpected` | In den Daten steht ein ungeplantes Modell. |

## Wie die Prüfung funktioniert

1. Das Programm bildet für jede Zeile eine SHA-256-Prüfsumme über ein kompaktes JSON-Array aus Modell, Rundennummer, Phase, Antwort und Dauer in Millisekunden. Die Prüfliste bleibt getrennt von der Tabelle.
2. Innerhalb einer Schreibtransaktion prüft es die ursprünglichen Schlüssel und Prüfsummen und gleicht die vorhandenen Schlüssel mit dem Versuchsplan ab. Der gemeinsame Primärschlüssel aus Modell und Runde verhindert Duplikate.
3. Es ergänzt nur offene Kombinationen und prüft vor dem Speichern den gesamten Lauf. Ein Test beschädigt beim Einfügen absichtlich eine neue Zeile und prüft, ob die Datenbank alle Ergänzungen zurücknimmt.

Die Simulation läuft in einem Prozess. Sie setzt eine vertrauenswürdige Prüfliste voraus und kann spätere künstliche Antworten zum Abgleich erneut erzeugen. Ein echter Neustart braucht dauerhaft gespeicherte Daten und eine separat geschützte Prüfliste. Reale Modellantworten können bei einer Wiederholung abweichen.

Verwandte Beispiele sind die [Wiederherstellung von Dateibeständen](../../13-evidence-recovery/README.md) und die [Auswertung von Benchmark-Telemetrie](https://github.com/matesc4/benchmark-quality-telemetry/blob/main/README.de.md).

## Optionale lokale Webansicht und CSV-Export

Die beiden Zusatzpakete einmalig in einer virtuellen Umgebung installieren. Die Kommandozeile und die Tests für den Bericht funktionieren weiterhin ohne diese Pakete.

```sh
python -m pip install fastapi uvicorn
python -B web.py
```

Den [deutschen Bericht](http://127.0.0.1:8000/de) öffnen und **Alle 160 Zeilen herunterladen (CSV)** auswählen. Oben lässt sich zur [englischen Ansicht](http://127.0.0.1:8000/) und wieder zurück wechseln. Beide Ansichten liefern dieselbe CSV mit englischen Spaltennamen. Der Server lauscht ausschließlich auf der lokalen Loopback-Adresse. Beim Start erzeugt er ein frisches Beispiel im Arbeitsspeicher. Er greift weder auf externe Dienste noch auf persönliche Dateien zu. Strg+C beendet den Server.

Die CSV enthält jede Runde. Um die Mediane nachzurechnen, die Spalte `phase` auf `measure` filtern. Die Spalte `source` unterscheidet die 101 ursprünglichen von den 59 ergänzten Zeilen. Der Test der Webrouten läuft automatisch, sobald FastAPI verfügbar ist. Getestet mit Python 3.13, FastAPI 0.168.5 und Uvicorn 0.58.0.
