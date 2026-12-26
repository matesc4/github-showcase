**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Sind alle drei Felder lesbar?

Ein Byte entscheidet, ob ein Feld vollständig ist. Vergleiche vier Varianten desselben kleinen Dateikopfs, ohne ein Modell zu laden.

![Der Kopf nennt drei Felder. Orbit braucht fünf Byte, aber nur vier sind vorhanden.](preview.de.svg)

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Ein Byte entfernen** lässt zwei vollständige Felder übrig. Für das letzte Textfeld `Orbit` sind fünf Byte angegeben, doch es endet nach `Orbi`.
2. **Byte ergänzen** stellt das fehlende Byte mit dem Hexwert `74` wieder her. Jetzt sind alle drei Felder lesbar.
3. **Länge erhöhen** ändert ein Byte der Längenangabe. Der Leser lehnt die Anforderung ab, bevor er den Wert liest.
4. **Ungültiges UTF-8** ersetzt das i in Orbit durch `FF`. Die Anzeige zählt Bytepositionen ab 0. Bei einer Kürzung markiert sie das erste fehlende Byte, bei einer zu großen Längenangabe den Feldanfang und das manipulierte Byte.

[Weiter zum GGUF-Vergleich mit CLI und striktem Modus](../12-gguf-comparator/README.md)

## So funktioniert es

`fixtureGGUF` erzeugt einen Dateikopf und drei Metadateneinträge im Arbeitsspeicher. `inspectGGUF` prüft Kennung, Version, Zähler und jede Länge, bevor die Leseposition weiterrückt. Vorzeichenlose 64-Bit-Längen bleiben bis zum Ende der Grenzprüfung vom Typ `BigInt`.

Das Beispiel akzeptiert höchstens 4.096 Byte und acht Einträge. Jeder Schlüssel muss eindeutig sein und aus 1–64 Byte bestehen. Erlaubt sind A–Z, a–z, Ziffern, Punkte und Unterstriche. Als Werte sind ausschließlich UTF-8-Zeichenketten (Typ 8) bis 128 Byte zulässig. Arrays, andere Werttypen, Tensordaten und nachfolgende Bytes bleiben ausgeklammert.

## Grenzen

Der Leser unterstützt einen kleinen Ausschnitt von GGUF v3 in Little-Endian-Reihenfolge mit null Tensoren. Ein lesbarer Kopf sagt nichts über die Lauffähigkeit eines Modells aus.

## Tests

Starte die Tests in diesem Verzeichnis mit Node.js ab Version 20. Es sind keine zusätzlichen Pakete nötig.

~~~sh
node --test test.mjs
~~~

Die Tests prüfen jede mögliche Kürzung, ungültige Köpfe, Grenzwerte, nicht unterstützte Typen, fehlerhaftes UTF-8 und eine Ansicht mit verschobenem Startpunkt. Ein nachgebildetes Browserdokument prüft jeden Fall in beiden Sprachen.
