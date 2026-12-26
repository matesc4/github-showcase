**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Café finden, auch ohne Akzent

Zwei Einträge tragen denselben Titel. Kombiniere Text und Zeilennummer, um einen davon zu finden. Probiere „cafe #7“ und entferne dann die Nummer.

![Die Suche cafe #7 findet Café Luma in Zeile 7 und schließt den gleichen Titel in Zeile 70 aus.](preview.de.svg)

Die Treffer springen zur jeweiligen Zeile im erfundenen Importprotokoll. `cafe #7` und `cafe #70` führen zu zwei verschiedenen Einträgen mit demselben Namen. Die Suche normalisiert ausschließlich den Vergleichstext.

## So funktioniert es

Für den Vergleich wird Text kleingeschrieben, per Unicode NFD zerlegt und von kombinierenden Zeichen befreit. `ß` und `ẞ` werden zu `ss`. Durch Leerraum getrennte Wörter müssen alle als Teil des Titels vorkommen. Die Reihenfolge ist egal. Ein Ausdruck mit führendem `#` muss die ganze Zeilenkennung treffen. `#07`, `#7x` und `#` treffen also nicht auf `#7` zu. Eine leere Eingabe zeigt alle Zeilen. Der Suchtext bleibt im Eingabefeld und wird weder als HTML noch als regulärer Ausdruck interpretiert.

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. `cafe #7` ausprobieren. Nur `#7 Café Luma` passt. `#70` hat zwar den richtigen Titel, aber eine andere Nummer.
2. `luma cafe` zeigt beide Einträge trotz vertauschter Wortfolge. `strasse` findet `Straße Lima`.
3. `buHne` findet `Bühne Sol`. Probiere `[` oder `<b>` für eine wörtliche Suche. **Leeren** zeigt wieder alle Zeilen.

## Grenzen

Der einfache Filter ist für Beispiele in lateinischer Schrift ausgelegt. Er bietet keine Rechtschreibkorrektur, Wortstammanalyse oder sprachspezifische Sortierung. „ü“ entspricht „u“, aber nicht „ue“. Die Originaltexte bleiben unverändert.

## Tests ausführen

In diesem Ordner mit Node.js ab Version 20, ohne zusätzliche Pakete

```sh
node test.mjs
```

Die Tests prüfen Akzente in zusammengesetzter und zerlegter Schreibweise, Groß- und Kleinschreibung, ß, exakte Kennungen, Satzzeichen, leere Eingaben und HTML-ähnlichen Text. Die Tests führen das eingebettete JavaScript der Demo aus und prüfen beide Sprachen mit einer vereinfachten DOM-Nachbildung.
