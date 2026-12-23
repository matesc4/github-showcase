**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Bleiben beide Änderungen erhalten?

A und B bearbeiten denselben Titel ab Version 1. Entscheide, wer zuerst speichert, und vergleiche das Ergebnis mit einem ungeprüften Schreibzugriff.

![Zwei Entwürfe starten bei Version 1. A speichert Luna als Version 2. B behält Nova als ungespeicherten Entwurf.](preview.de.svg)

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Erst A, dann B** speichert `Luna` als Version 2. B behält `Nova` auf Basis von Version 1.
2. **Erst B, dann A** dreht die Reihenfolge um. Wieder zählt die erste Änderung.
3. **Gemeinsam prüfen** zeigt eine bewusste Entscheidung nach dem Lesen von Version 2. Die Kombination `Luna + Nova` wird als Version 3 gespeichert.
4. **Prüfung auslassen** lässt die zweite Änderung die erste unbemerkt überschreiben.

## So funktioniert es

Jeder Entwurf merkt sich seine Ausgangsversion. `writeIfCurrent` vergleicht sie mit der gespeicherten Version. Bei einer Abweichung bleibt der Vorschlag separat erhalten. Bei Übereinstimmung ändert die Funktion den Titel und erhöht die Version in einem Schritt.

In [cas.py](cas.py) prüft ein einzelner SQL-Befehl die Version in seiner `WHERE`-Bedingung. In diesem Beispiel mit genau einem Datensatz bedeutet null geänderte Zeilen einen veralteten Entwurf. Das Skript spielt beide Reihenfolgen mit temporären Datenbanken durch und entfernt sie beim Beenden. Entwürfe bleiben während des Durchlaufs im Speicher. Es gibt keine automatische Zusammenführung oder Wiederholung.

Das optionale SQLite-Beispiel und seine Tests starten in diesem Verzeichnis mit Python ab Version 3.10. Im Paralleltest lesen zwei Threads dieselbe Version, bevor einer schreiben darf.

~~~sh
python -B cas.py
python -B -m unittest -v test_cas
~~~

## Grenzen

Die Browserdemo simuliert die Reihenfolge im Speicher. Ein optionales Python-Beispiel nutzt zwei SQLite-Verbindungen. Die Versionsprüfung wirkt nur, wenn alle Beteiligten dieselbe Regel einhalten.

## Tests

Starte die Tests in diesem Verzeichnis mit Node.js ab Version 20. Es sind keine zusätzlichen Pakete nötig.

~~~sh
node --test test.mjs
~~~

Die JavaScript-Tests prüfen beide Reihenfolgen, wiederholt veraltete Versuche, eine bewusste Zusammenführung und einen Verlust bei ausgeschalteter Versionsprüfung. Ein nachgebildetes Browserdokument prüft jeden Fall in beiden Sprachen.
