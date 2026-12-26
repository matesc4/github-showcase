**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Welche Zeilen sind noch brauchbar?

Ein fehlerhafter Datensatz kann einen ganzen Import unterbrechen. Prüfe jede Zeile einzeln und sieh, wo der nächste brauchbare Datensatz beginnt.

![Vier JSON-Datensätze. Zeilen 1 und 4 sind gültig. Zeile 2 hat einen Syntaxfehler, Zeile 3 einen doppelten Schlüssel.](preview.de.svg)

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Gemischte Daten** akzeptiert Zeilen 1 und 4. In Zeile 2 ist die Syntax fehlerhaft. Zeile 3 enthält zwei Werte für denselben Schlüssel.
2. **Unicode-Trennzeichen** zeigt zwei Trennzeichen innerhalb einer Zeichenkette. Beide Datensätze bleiben gültig.
3. **Bytegrenze** überspringt eine Zeile mit 34 Byte und fährt mit Zeile 3 fort.
4. **Verschachtelte Objekte** zeigt den Unterschied zwischen gleichnamigen Schlüsseln in getrennten Objekten und zwei Schreibweisen desselben Schlüssels innerhalb eines Objekts.

## So funktioniert es

`checkLines` trennt am Zeilenvorschub LF, entfernt das CR bei CRLF und ignoriert ein einzelnes leeres Segment nach dem letzten LF. Eine Leerzeile zwischen Datensätzen zählt als Fehler. Jede Zeile darf einen beliebigen JSON-Wert enthalten. Die Grenzen liegen bei 4.096 UTF-8-Byte für die Eingabe und 32 Byte je Datensatz ohne Zeilenende.

Nach erfolgreicher Syntaxprüfung durch `JSON.parse` liest `hasDuplicate` den ursprünglichen Text. Es decodiert jeden Schlüssel und führt pro Objekt eine eigene Menge. Doppelte Schlüssel gelten im Beispiel als Fehler, auch wenn der Parser sie akzeptieren würde. Der Bericht enthält nur Zeilennummern, Bytezahlen und Statuscodes. Die Ansicht zeigt die künstlichen Eingaben zum Vergleich.

## Grenzen

Die Demo prüft kleine, bereits decodierte JavaScript-Zeichenketten auf Syntaxfehler und doppelte Schlüssel. Das Datenschema und die ursprüngliche Dateicodierung bleiben ungeprüft.

## Tests

Starte die Tests in diesem Verzeichnis mit Node.js ab Version 20. Es sind keine zusätzlichen Pakete nötig.

~~~sh
node --test test.mjs
~~~

Die Tests prüfen unvollständige Datensätze, maskierte Anführungszeichen, verschachtelte Objekte, Leerzeilen, Unicode-Trennzeichen, exakte Bytegrenzen und ein fehlendes letztes LF. Ein nachgebildetes Browserdokument prüft jeden Fall in beiden Sprachen.

## Zeilenweise Prüfung für Logs

[check_log.py](check_log.py) liest mit Python ab 3.10 eine Datei oder die Standardeingabe (`-`). Das [Beispielprotokoll](sample.jsonl) enthält bewusst zwei Fehler.

~~~sh
python -B check_log.py sample.jsonl
python -B -m unittest -v
~~~

Die CLI meldet je Fehler die Zeile und die UTF-8-Byteposition innerhalb der Zeile, jeweils ab 1. `duplicate` markiert das öffnende Anführungszeichen des wiederholten Schlüssels. Weitere Codes sind `syntax`, `utf8`, `long` und `depth`. Ab der 129. Verschachtelungsebene meldet die CLI das öffnende Zeichen. Nur wenn der Parser früher seine eigene Grenze erreicht, bleibt die Position unbekannt (`null`). Die Ausgabe enthält keine Log-Inhalte. Die letzte Zeile fasst das Ergebnis zusammen, hier `{"lines":5,"valid":3,"invalid":2}`.

Der Standardwert von `--max-bytes` ist 65.536 pro Zeile, zulässig sind 1 bis 1.048.576 ohne LF oder CRLF. Übergroße Zeilen werden in begrenzten Blöcken verworfen. Rückgabewert 0 bedeutet fehlerfrei, 1 bedeutet fehlerhafte Zeilen und 2 steht für Aufruf- oder Ein-/Ausgabefehler. Die Prüfung umfasst kein Datenschema.
