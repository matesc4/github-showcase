**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Hat das Werkzeug wirklich gehandelt?

**„Erledigt. Die Karte für den Lesesaal ist jetzt abgeschlossen.“** Diese Antwort erscheint in vier Varianten desselben Auftrags. Nur in einer davon lässt sich das gewünschte Ergebnis am Aufgabenbrett bestätigen.

Alle vier Fälle sind erfunden. Sie zeigen, wie sich bei einem lokalen KI-Assistenten die gemeldete Aktion mit dem sichtbaren Ergebnis vergleichen lässt.

![A und C zeigen je eine erledigte Karte mit unterschiedlicher Kennung.](preview.de.svg)

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline.

## Ein Auftrag, zwei ähnliche Karten

Auf einem lokalen Aufgabenbrett stehen zwei Reparaturen. Nach Abschluss der Arbeit im Lesesaal soll die zugehörige Karte in die Spalte **Erledigt** wechseln. Die Karte für die Werkstatt soll **Offen** bleiben.

| Karte | Aufgabe | Vorher | Gewünschter Zustand |
|---|---|---|---|
| A17 | Lampe ersetzen im Lesesaal | Offen | Erledigt |
| A18 | Lampe ersetzen in der Werkstatt | Offen | Offen |

Nach der Erfolgsmeldung fragt eine zweite Anwendung den Zustand des Bretts ab. Jede Variante beginnt mit denselben zwei offenen Karten.

## Was ist nachher sichtbar?

| Fall | A17 · Lesesaal | A18 · Werkstatt | Was der Vergleich belegt |
|---|---|---|---|
| A | **Erledigt** | Offen | Der sichtbare Zustand entspricht dem Auftrag. |
| B | Offen | Offen | Beide Karten stehen noch am Ausgangspunkt. Die Erfolgsmeldung widerspricht dem sichtbaren Ergebnis. |
| C | Offen | **Erledigt** | Die falsche Karte hat die Spalte gewechselt. |
| D | Unbekannt | Unbekannt | Die Abfrage hat kein Ergebnis geliefert. Der Ausgang bleibt offen. |

## Der aufschlussreichste Vergleich

In **A und C** ist jeweils genau eine Karte erledigt. Wer nur die Anzahl abgeschlossener Aufgaben prüft, hält beide Fälle für gleich. Erst die Kartenkennung zeigt, welche Reparatur das Brett als abgeschlossen führt. Im Fall C könnte die Werkstatt dadurch aus der Liste offener Arbeiten verschwinden.

Auch **B und D** unterscheiden sich. In B liegt eine Aufnahme mit zwei offenen Karten vor. In D fehlt die Aufnahme. Hier wäre eine erneute Abfrage sinnvoll, bevor jemand dieselbe Änderung noch einmal auslöst.

## Selbst nachprüfen

Wähle „Nur erledigte Karten zählen“ und wechsle zwischen A und C. Schalte die Option wieder aus. Vergleiche danach B und D.

Die [deutschen Beispieldaten](beispiele.json) und die [englische Fassung](examples.json) enthalten den Ausgangszustand, das Ziel und die vier Beobachtungen. Die gemeinsame Antwort gilt für alle Fälle. Vergleiche zunächst nur die Zahl der erledigten Karten und anschließend die Spalte jeder Kartenkennung. Ein fehlender Zustand ist als `null` erfasst.

**Grenze der Aussage.** Selbst in Fall A belegt der Vergleich nur den passenden Zustand zum Zeitpunkt der Abfrage. Wer die Änderung ausgelöst hat, lässt sich daraus allein nicht bestimmen. Es wurden weder ein reales Modell noch ein Werkzeug getestet. Aus den vier Beispielen ergibt sich keine Erfolgsquote.

## Interaktion testen

Mit Node.js ab Version 20 führt `node --test test.mjs` den eingebetteten Code in einer vereinfachten Nachbildung der Seite aus. Der Test prüft beide Sprachen ohne Netzwerkzugriff.

## Eigene Beobachtung prüfen

Setze beide Häkchen und wähle **Beide Karten prüfen**. A17 erfüllt das Ziel, aber A18 hat sich ebenfalls geändert. `checkSnapshot` prüft A17 gegen den Auftrag und A18 gegen den Ausgangszustand. Nur zwei bestätigte Teilprüfungen ergeben Erfolg. Eine fehlende Beobachtung bleibt unbekannt. `node --test test.mjs` prüft alle vier Kombinationen, unvollständige Beobachtungen und die Sprachumschaltung. Die Häkchen verändern nur die lokale Simulation.
