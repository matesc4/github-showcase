# Failover nach Ausfall eines Anwendungsprozesses

Deutsch · [English](README.en.md) · [Incident-Triage](../README.md) · [Alle zehn Läufe ansehen](https://matesc4.github.io/github-showcase/11-incident-triage/labs/index.html?lang=de#failover)

Wie lange dauert es, bis ein Client nach dem Ende des aktiven Prozesses wieder eine gültige Antwort sieht? Dieser Versuch misst den Wechsel zwischen zwei echten, zustandslosen Python-Prozessen. Eine eigenständige Client-Probe sendet über denselben lokalen Einstieg weiter, während der Versuchsleiter den aktiven Prozess beendet.

**Messung auf einem Rechner** · In fünf Läufen unter [Windows](evidence/failover-windows.json) mit Python 3.13.14 und fünf unter [Ubuntu in WSL](evidence/failover-linux.json) mit Python 3.14.4 folgte auf sechs erfolgreiche Anfragen jeweils ein Fehler. Die erste gültige Ersatzantwort traf 96,308 bis 99,272 ms nach dem bestätigten Prozessende ein. Das schließt die Wartezeit bis zur nächsten Probe ein. Die 320 Anfragen erlauben keine Aussage über die Verfügbarkeit des Rechners.

| Rolle | Beobachtbares Verhalten |
|---|---|
| Primärer Dienst und Ersatzdienst | Jeder beantwortet die Sequenznummer einer Anfrage mit seiner eigenen Kennung. Beide müssen vor der Injektion antworten. |
| Router | Leitet zunächst an den primären Dienst weiter. Bei einem Verbindungsfehler meldet er die betroffene Anfrage als fehlgeschlagen und wechselt für die nächste Anfrage zum Ersatzdienst. |
| Probe | Sendet 32 fortlaufend nummerierte Anfragen im Sollabstand von 50 ms, ohne Wiederholung. Sie sieht weder die Backends noch den Steuerkanal des Versuchsleiters. |
| Versuchsleiter | Beendet nach sechs nachgewiesenen Primärantworten ausschließlich den eigenen primären Kindprozess. Er erfasst den Aufruf und das bestätigte Prozessende getrennt. |

## Selbst ausführen

Im Verzeichnis dieser README mit Python 3.13 (Standardbibliothek) ausführen. Die Offline-Tests benutzen ausschließlich künstliche Zeitspuren.

```console
python -B -m unittest discover -p "test_*.py" -v
```

Diese beiden Einstiege starten echte lokale Prozesse. Der erste führt den Versuch aus. Der zweite prüft zwei Fehlerfälle. Bei einem Lesefehler im Vorabtest müssen beide gestarteten Dienste enden. In einer zweiten vollständigen Messreihe simuliert der Versuchsleiter nach dem Schließen aller Kanäle einen Fehler beim Aufräumen. Auch bei bestätigtem Exit aller vier Prozesse muss er diesen Lauf als fehlgeschlagen melden. Das Ergebnis dieser Gegenprobe steht in `late_error`.

```console
python -B run.py --live
python -B check_cleanup.py --live
```

Jeder Live-Einstieg schreibt ein JSON-Dokument auf stdout. Exitcode 0 bedeutet, dass die jeweilige Prüfung bestanden wurde. Für eine auswertbare Wiederholung die Ausgabe jedes Laufs in einer separaten eigenen Datei außerhalb des Quellordners speichern. Bei der späteren CI-Prüfung mindestens drei unabhängige Läufe durchführen und auch fehlgeschlagene Läufe behalten.

## Messprotokoll lesen

Alle Zeitstempel in `samples` und `events` zählen Nanosekunden seit demselben monotonen Startzeitpunkt. Für jede Anfrage sind Beginn, Ende, Status und bestätigte Dienstkennung enthalten. Fehler haben keine Dienstkennung. `metrics` enthält Gesamtzahl, beobachtete Fehler, Probe-Timeouts, Sollintervall, beide Timeouts und den größten Abstand zwischen zwei Anfragestarts. Der Router wartet maximal 100 ms je Socketoperation auf einen Backend-Austausch, die Probe maximal 200 ms je Socketoperation am Einstieg.

- `first_standby_after_confirmed_exit_ms` misst vom bestätigten Prozessende bis zum Abschluss der ersten erfolgreichen Ersatzanfrage, die danach gestartet wurde.
- `three_standby_after_confirmed_exit_ms` endet beim Abschluss der dritten aufeinanderfolgenden gültigen Ersatzantwort. Auch die letzten drei Anfragen müssen erfolgreich vom Ersatzdienst beantwortet werden.
- Eine schon vor dem bestätigten Ende gestartete Anfrage bleibt im Protokoll, geht aber nicht in diese beiden Zeitmaße ein. Ein Startabstand über 250 ms, ein falscher Antwortinhalt oder ein ungeklärter Prozessstatus lässt den Lauf scheitern.
- `cleanup.exit_codes` gibt für jeden gestarteten Prozess den beobachteten Exitcode wieder. Nach erfolgreicher Injektion hat der primäre Dienst einen von null verschiedenen Code, Router, Probe und Ersatzdienst enden regulär mit null.

## Reichweite und Grenzen

Vier kurzlebige Kindprozesse auf einem Rechner teilen ausschließlich vorher verbundene lokale Socketpaare und einen privaten Ergebniskanal. Es gibt keine konfigurierbare Zieladresse, keinen langlebigen Dienst, keine Anmeldedaten und keine Paketinstallation. Beim Abbruch räumt der Versuchsleiter anhand seiner eigenen Prozessobjekte auf. Der Versuch erfasst einen Prozessausfall bei weiter laufendem Rechner und Router. Er prüft weder Knoten- noch Routerausfall, Datenerhalt oder Produktionsverfügbarkeit. Zwischen zwei Anfragen kann eine Unterbrechung unbemerkt bleiben. Die gemessene Zeit enthält auch Wartezeit bis zur nächsten Probe.

**Interviewfrage:** Warum beginnt die Auswertung beim bestätigten Prozessende? Die Betriebssystemanforderung zum Beenden und der nachgewiesene Exit können zeitlich auseinanderliegen. Beide Ereignisse und die einzelnen Anfragegrenzen bleiben erhalten, sodass sich die Auswertung nachvollziehen lässt.
