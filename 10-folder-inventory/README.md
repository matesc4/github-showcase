**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Wann ist die Dateizählung vollständig?

Eine Verknüpfung führt zum Startordner zurück. Probiere einen nachgebildeten Windows-Ordnerbaum aus und beobachte, was Lesefehler oder feste Grenzen ändern.

![Zwei Dateien umfassen zusammen zwölf Byte. Ein Rückverweis von Sub auf Lab wird übersprungen.](preview.de.svg)

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Rückverweis** zählt zwei Dateien mit zwölf Byte und überspringt eine Verknüpfung.
2. **Zugriff verweigert** zählt eine Datei mit fünf Byte. Durch den unlesbaren Zweig bleibt das Ergebnis unvollständig.
3. **Fünf Dateien, Limit 2** stoppt nach zwei Einträgen innerhalb desselben Ordners.
4. **Zwei Dateien, Limit 2** verbraucht alle erlaubten Schritte. Die Zählung ist trotzdem vollständig, weil kein Eintrag übrig ist.

## So funktioniert es

Der Browser arbeitet zuerst in die Tiefe und merkt sich die Position in jedem geöffneten Ordner. Jeder untergeordnete Eintrag kostet einen Schritt, auch ein Ordner oder ein übersprungener Link. Der Startordner zählt nicht mit. Die Grenze von 0 bis 500 Schritten wird vor jedem Eintrag geprüft. Ein ausgeschöpftes Limit allein beweist noch keine Lücke.

Das optionale Beispiel [inventory.py](inventory.py) durchsucht mit Python ab Version 3.10 und `os.scandir` einen temporären Baum Ebene für Ebene. Fünf gleich große Dateien machen das Ergebnis unabhängig von der Reihenfolge. Der Iterator kann einen Eintrag vorausschauen, um Restarbeit zu erkennen. Der Baum muss während des Durchlaufs unverändert bleiben. Die Zählung erfasst Dateieinträge, auch mehrere Hardlinks auf dieselbe Datei. Sie erstellt keine Momentaufnahme des Dateisystems.

~~~sh
python -B inventory.py
python -B -m unittest -v test_inventory
~~~

Das Python-Beispiel liefert bei Limit 2 zwei Dateien mit acht Byte und bei Limit 5 fünf Dateien mit zwanzig Byte. Die Tests simulieren Zugriffsfehler und Windows-Reparse-Attribute, ohne Rechte zu ändern.

Unter Linux legt [test_inventory.py](test_inventory.py) zusätzlich einen echten Symlink `Sub/Back → ..` im temporären Verzeichnis an. Bei Limit 4 zählt der Test zwei Dateien mit zwölf Byte und den Ordner. Auch der Link zählt als ein Eintrag. Sein relativer Pfad steht in `skipped_paths`. Der Lauf folgt ihm nicht. Bei Limit 3 bleibt Restarbeit. Auf anderen Plattformen entfällt dieser Linux-Test.

## Grenzen

Der Browser durchsucht nur künstliche Einträge. Verknüpfungen und Windows-Reparse-Points bleiben ausgeklammert. Ein unlesbarer Zweig oder ein ungeprüfter Eintrag macht das Ergebnis unvollständig.

## Tests

Starte die Tests in diesem Verzeichnis mit Node.js ab Version 20. Es sind keine zusätzlichen Pakete nötig.

~~~sh
node --test test.mjs
~~~

Die Tests prüfen übersprungene Linkziele, unlesbare Ordner, einen Stopp innerhalb eines Ordners, das genaue Limit, leere Eingaben und ungültige Grenzen. Ein nachgebildetes Browserdokument prüft jeden Fall in beiden Sprachen.
