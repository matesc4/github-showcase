**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Lokale Bildvorbereitung

Eine Gerätekennung soll vor dem Teilen eines Bildes verschwinden. Dieses kleine Python-Werkzeug richtet ein einzelnes Bild aus, deckt auf Wunsch ein Rechteck schwarz ab und begrenzt die längste Seite. Es schreibt eine neue JPEG-Datei und lässt das Original unverändert.

| Eingabe · 960 × 600 px | Ausgabe · 720 × 450 px |
| --- | --- |
| ![Testgerät mit erfundener Kennung](examples/eingabe.png) | ![Kleineres JPEG mit abgedeckter Kennung](examples/ausgabe.jpg) |

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline.

Der Regler vergleicht zwei vorbereitete Dateien. Das Python-Programm erzeugt die Ausgabe.

Die reduzierte Arbeitsprobe ist eigenständig für diese Demo geschrieben. Das Testgerät und die Kennung sind erfunden.

## Vor der Installation

Für den Bildvergleich im Browser brauchst du kein Python. Wenn du das Python-Werkzeug ausprobierst, verwende nur die mitgelieferten oder andere vertrauenswürdige Testbilder.

[Pillow 13.0.0 ist von CVE-2026-137940 betroffen](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9). Der Bildhelfer öffnet nur JPEG und PNG und nutzt die betroffenen `ImageMath`-Operationen nicht. Die Bibliothek selbst bleibt betroffen. [Versionsstand und Tests](../SECURITY.md#bekannter-sicherheitshinweis-zu-pillow)

## Das Beispiel ausführen

Im Verzeichnis mit `photo.py` beginnen. Geprüft mit Python 3.12 und Pillow 13.0.0 unter Windows. Die folgenden Beispiele nutzen Python 3.13. Die Installation benötigt Zugriff auf das Python-Paket, die Bildverarbeitung selbst läuft lokal.

**Windows · PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe photo.py examples/eingabe.png demo.jpg --kante 720 --abdecken 573 375 234 52
.\.venv\Scripts\python.exe -B -m unittest -v
```

**Linux und macOS**

```sh
python3.13 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python photo.py examples/eingabe.png demo.jpg --kante 720 --abdecken 573 375 234 52
.venv/bin/python -B -m unittest -v
```

`demo.jpg` sollte wie die rechte Abbildung aussehen. Für jeden weiteren Durchlauf einen neuen Zieldateinamen wählen. Der Zielordner muss bereits existieren.

Deutsch ist die Voreinstellung. `--lang en --help` zeigt die englische Hilfe. `--edge` und `--cover` sind in beiden Sprachen gleichbedeutend mit `--kante` und `--abdecken`. Die [Tests](test_photo.py) vergleichen auch die Ergebnisse beider Aufrufe.

## So wird das Rechteck bestimmt

`--abdecken X Y BREITE HÖHE` verwendet Pixel im **aufrecht angezeigten Bild vor der Verkleinerung**. Die obere linke Ecke liegt bei (0, 0). X wächst nach rechts, Y nach unten. Im Beispiel werden die Spalten 573 bis 806 und die Zeilen 375 bis 426 einschließlich ersetzt. Das Rechteck muss vollständig im Bild liegen. Ohne diese Option bleibt der Bildinhalt sichtbar.

Die Reihenfolge ist wichtig. Beim Verkleinern fließen benachbarte Pixel ineinander. Deshalb überschreibt das Werkzeug die ausgewählten Pixel bereits vor der Skalierung. Ein Test erzeugt zwei Bilder, die nur innerhalb dieses Rechtecks verschiedene Farben haben. Beide müssen nach der Verarbeitung bytegleiche JPEGs ergeben.

## Grenzen

- Ein JPEG oder PNG mit höchstens 16 MiB und 24 Millionen Pixeln. Animierte Bilder werden abgewiesen. `--kante` erlaubt 1 bis 4096 Pixel, voreingestellt sind 1600. Kleine Bilder werden nicht vergrößert.
- Die Ausgabe übernimmt die Ausrichtung aus EXIF. Auf eine frische RGB-Fläche gelangen nur die Bildpunkte. EXIF einschließlich GPS, Kommentare und eingebettete Farbprofile werden nicht mitkopiert. Der Encoder kann eigene Formatangaben erzeugen.
- Transparente Bereiche liegen auf Weiß. JPEG-Kompression und der Verzicht auf Farbmanagement können Details und Farben verändern.
- **Vor der Weitergabe das gesamte Ergebnis prüfen.** Die Abdeckung erkennt keine sensiblen Inhalte automatisch. Ausreichend Rand einplanen, Spiegelungen und den Dateinamen kontrollieren. Das Werkzeug garantiert keine Anonymität.

## Interaktion testen

Mit Node.js ab Version 20 führt `node --test test.mjs` den eingebetteten Code in einer vereinfachten Nachbildung der Seite aus. Der Test prüft beide Sprachen ohne Netzwerkzugriff.

Im [Schema zum Pixeltest](index.html?lang=de) unterscheiden sich zwei weiße Bilder nur durch ein rotes oder blaues Rechteck. Der Test prüft zuerst, dass die PNG-Eingaben verschieden sind, und vergleicht nach Abdeckung und Verkleinerung alle Bytes der beiden JPEGs (43 × 26 Pixel).
