**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Was verraten sechs Kanten?

Ein Tetraeder kann geschlossen wirken, obwohl ein Dreieck fehlt, doppelt vorkommt oder verkehrt herum liegt. Prüfe jede Kante aus Sicht ihrer Nachbarflächen.

Wähle die Kantenkennung in einer Tabellenzeile. Die Grafik hebt die zugehörige Kante mit einer dunklen Kontur hervor. Die Auswahl bleibt beim Wechsel der Variante erhalten.

![Ein geschlossener Tetraeder und dasselbe Modell mit drei roten Randkanten nach Entfernen von ABC.](preview.de.svg)

## So funktioniert es

Die drei hinteren Flächen heißen `ADB`, `BDC` und `CDA`. Jede Fläche trägt drei gerichtete Kanten bei. Sortiert man ihre Endpunkte, landen `AB` und `BA` in einer Zeile. Bei einer geschlossenen, einheitlich orientierten Oberfläche ist jede Kante zweimal in Gegenrichtung belegt. Ein Eintrag bedeutet offen, drei oder mehr bedeuten zu viele Flächen. Zwei gleiche Richtungen weisen auf eine fehlerhafte Orientierung hin.

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Geschlossen** wählen. Mit `ABC` ergeben sich sechs korrekte Kanten und keine Auffälligkeiten.
2. **Fläche fehlt** wählen. Die drei Randkanten AB, AC und BC werden rot. Die Kanten zu D bleiben korrekt.
3. **Doppelte Fläche** und **Umgedrehte Fläche** ausprobieren. Dieselben drei Kanten sind nun dreifach belegt oder laufen zweimal in gleicher Richtung. Die Pfeile in der Tabelle zeigen den Unterschied.

## Grenzen

Geprüft werden gemeinsame Punktkennungen im Dreiecksnetz. Der Test erkennt weder Überschneidungen noch eine insgesamt nach innen gerichtete Oberfläche. Er garantiert keine Druckbarkeit. Die Projektion ist fest.

## Tests ausführen

In diesem Ordner mit Node.js ab Version 20, ohne zusätzliche Pakete

```sh
node test.mjs
```

Geprüft werden die vier Modelle, ungültige Dreiecke, zyklische Umordnungen, die Umkehr aller Dreiecke und die Reihenfolge der Flächen. Die Tests führen das eingebettete JavaScript der Demo aus und prüfen beide Sprachen mit einer vereinfachten DOM-Nachbildung.
