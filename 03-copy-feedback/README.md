**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Wie lange bleibt „Kopiert“ sichtbar?

Kopiere zwei Farben kurz hintereinander. Bewege die virtuelle Uhr und prüfe, ob der erste Timer die zweite Bestätigung zu früh ausblendet.

![Die zweite Kopie startet bei 1 500 ms. Ihre Bestätigung bleibt über den ersten Timer bei 2 000 ms hinaus bis 3 500 ms sichtbar.](preview.de.svg)

## So funktioniert es

Eine erfolgreiche Kopie startet eine 2 000 ms lange Bestätigung. Jeder Klick bekommt eine eindeutige Kennung. Nur die jüngste Antwort darf eine Meldung anzeigen. Alte Timer können eine neuere Meldung nicht löschen. Beim Schließen entfallen offene Aktionen und die Meldung. Der simulierte Inhalt der Zwischenablage bleibt bestehen.

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Zwei Kopien** kopiert Blau bei 0 ms und Petrol bei 1 500 ms. **+500 ms** wählen. Bei 2 000 ms erlischt die Meldung im Vergleich. Der geschützte Timer lässt sie stehen.
2. **+1499 ms** und **+1 ms** auswählen. Bei 3 499 ms ist die zweite Meldung noch sichtbar. Bei 3 500 ms erlischt sie.
3. **Zurücksetzen**, dann **Blau verzögert** und **Petrol kopieren** wählen. Um 500 ms vorspulen. Die alte Antwort kann Petrol nicht ersetzen. Den Ablauf wiederholen und die Ansicht vor dem Vorspulen schließen, um alles Ausstehende zu verwerfen.

## Grenzen

Zeit vergeht nur per Knopfdruck. Zwischenablage und Antworten werden im Arbeitsspeicher simuliert. Die Demo greift weder auf die echte Zwischenablage noch auf deine Dateien zu.

## Tests ausführen

In diesem Ordner mit Node.js ab Version 20, ohne zusätzliche Pakete

```sh
node test.mjs
```

Die Tests vergleichen beide Timer am exakten Grenzwert, lassen eine ältere Antwort verspätet eintreffen und schließen und öffnen die Ansicht bei anstehenden Aktionen. Die Tests führen das eingebettete JavaScript der Demo aus und prüfen beide Sprachen mit einer vereinfachten DOM-Nachbildung.

**Asynchrone Oberflächen** · [01 Späte Antworten](../01-late-responses/README.md) · [02 Speichern während der Eingabe](../02-save-while-typing/README.md)
