**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Ist das die richtige ZIP-Datei?

Ein Archiv kann alle Prüfsummen bestehen und dennoch eine geänderte Datei enthalten. Vergleiche Namen und Bytes mit einer getrennten Vorgabe.

![Ein lesbares ZIP-Archiv hat korrekte Prüfsummen, enthält in tone.txt aber 441 statt 440.](preview.de.svg)

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Zusätzliche Datei** findet neben den zwei erwarteten Einträgen auch `tmp.txt`.
2. **Geänderte Bytes** zeigt in `tone.txt` den Wert `441` statt `440`. Beide Zeichenketten sind gleich lang.
3. **Fehlende Datei** und **Doppelter Name** zeigen, warum der Blick auf die einzelnen vorhandenen Dateien allein zu kurz greift.
4. **Genau passend** akzeptiert genau eine `dot.txt` mit dem Inhalt `dot` und eine `tone.txt` mit dem Inhalt `440`.

## So funktioniert es

`sampleZip` decodiert eines von fünf eingebetteten ZIP-Archiven. `storedEntries` gleicht das zentrale Verzeichnis mit den lokalen Einträgen ab und berechnet die CRC-32-Prüfsumme der Inhalte im Speicher neu. `compareZip` vergleicht jeden Namen, jedes Byte und die Anzahl der Vorkommen mit zwei festen Vorgaben außerhalb der Archive.

Der Leser erwartet aufeinanderfolgende Einträge in Verzeichnisreihenfolge, einfache ASCII-Dateinamen, höchstens acht Einträge und maximal 4.096 Byte. Kompression, Optionen und Kommentare sind ausgeschlossen. Das Beispiel prüft den Inhalt der vorbereiteten Fälle. Die Echtheit und beliebige ZIP-Formate bleiben ungeprüft.

## Grenzen

Die Seite enthält fünf kleine künstliche ZIP-Archive. Der Leser unterstützt nur deren einfachen Aufbau ohne Kompression. Er schreibt keine Dateien auf die Festplatte.

## Tests

Starte die Tests in diesem Verzeichnis mit Node.js ab Version 20. Es sind keine zusätzlichen Pakete nötig.

~~~sh
node --test test.mjs
~~~

Die Tests prüfen alle fünf Vergleiche, einen bekannten CRC-32-Wert, ein Byte mit veralteter Prüfsumme und mehrere beschädigte Köpfe. Ein nachgebildetes Browserdokument prüft jeden Fall in beiden Sprachen.
