**Deutsch** · [English](README.en.md) · [Galerie](../index.html?lang=de)

# Ist diese Aufgabe wirklich erledigt?

[Interaktive Offline-Demo öffnen](index.html?lang=de).

Ein einfacher Bearbeiter verarbeitet drei erfundene Textdateien. Die erwarteten Ergebnisse stehen von Hand vorgegeben in den Testdaten; sie werden nicht aus der Bearbeitermeldung abgeleitet. Ein gespeicherter Fortschrittshinweis und eine aktuelle Ausgabe sind unterschiedliche Arten von Information.

## Ausprobieren

1. Die Demo beginnt nach der Unterbrechung bei A.txt; Ausgaben für B.txt und C.txt fehlen.
2. **Erledigt melden** wählen. Die Meldung lautet jetzt Erledigt, aber die unabhängige Prüfung bleibt bei 1 von 3.
3. **Fortsetzen & prüfen** wählen. Der Bearbeiter erstellt B.txt und C.txt erneut; die passende Ausgabe A.txt bleibt unverändert.
4. **B überarbeiten** wählen. B.txt hat eine neue Eingaberevision. Der Fortschrittshinweis bleibt bei 3 von 3, aber nur zwei Ergebnisse stimmen.
5. Fortsetzen, dann **Ausgabe C entfernen** oder **Ausgabe A verfälschen**. Die Prüfung erkennt fehlende oder falsche Ergebnisse unabhängig von der Meldung.
6. Erneut fortsetzen. Alle Ergebnisse stimmen; ein weiterer Wiederanlauf erzeugt keine neuen Ausgaben.

Die erwarteten Ergebnisse sind transparent. Der Bearbeiter entfernt Rand-Leerzeichen und wandelt Eingaben in Großbuchstaben um. Die Prüfung vergleicht Ergebnis und Revision mit den manuell vorgegebenen Testdaten. Eine reine Erfolgsmeldung gilt nicht als Nachweis.

## Tests

Im Hauptordner des Repositorys mit Node.js 22 oder neuer starten:

```sh
node --test 13-evidence-recovery/test.mjs
```

Die Tests führen dieselben Browserskripte in Node mit einem einfachen DOM-Modell aus. Sie prüfen Unterbrechung, falsche Erfolgsmeldung, fehlende Ausgabe, alte Revision, falsches Ergebnis, gezieltes Fortsetzen, Mehrfachausführung ohne neue Ausgaben sowie beide Sprachfassungen.

## Umfang

Alle Ein- und Ausgaben sind erfunden und nur für die Dauer der Seite im Arbeitsspeicher vorhanden. Eine Revisionsbezeichnung ist kein kryptografischer Nachweis. Die Demo kennt die erwarteten Ergebnisse und zeigt den Unterschied zwischen Fortschrittshinweis, Erfolgsmeldung und unabhängiger Prüfung. Sie liest und schreibt keine lokalen Dateien, speichert keine Checkpoints über das Neuladen der Seite hinweg, verbindet sich mit keinem Dienst, prüft keinen Agenten und behandelt weder gleichzeitige Schreibzugriffe noch produktiven Wiederanlauf.

Der Quellcode wurde für diese Demonstration neu geschrieben. Siehe die [Repository-Lizenz](../LICENSE).
