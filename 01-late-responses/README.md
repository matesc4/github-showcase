**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Kann eine späte Antwort die Farbe ändern?

Du öffnest Palette A, wechselst zu B und wieder zu A. Die aktuelle Anfrage zeigt Blau. Eine viel ältere Antwort für A liefert Rot. Welche Farbe soll bleiben?

![Nur bei der Prüfung des Palettennamens ersetzt die verspätete rote Antwort das aktuelle Blau.](preview.de.svg)

## So funktioniert es

Zwei Anfragen für A haben denselben Namen und beziehen sich auf verschiedene Zeitpunkte. Beide Ansichten spielen dieselben sechs Ereignisse ab. Die erste übernimmt jede Antwort zur offenen Palette. Die zweite vergibt bei jedem Besuch eine neue Kennung und übernimmt nur die Antwort zur aktuellen Anfrage. Jede Antwort wird höchstens einmal verarbeitet.

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

Wähle eine der sechs Antwortfolgen. Die ID-Prüfung übernimmt immer Antwort 3. Der reine Palettenvergleich zeigt am Ende Rot, falls Antwort 1 später als Antwort 3 eintrifft.

### Voreingestellte Folge 2 → 3 → 1

1. **Zum Anfang** wählen und A → B → A durchgehen. Jeder Aufruf erhält eine eigene Kennung.
2. Bei Schritt 4 verwerfen beide Ansichten die ockerfarbene Antwort für B. In Schritt 5 zeigen beide Blau für A.
3. Bei Schritt 6 wechselt die reine Palettenprüfung auf Rot. Die Prüfung der Anfrage behält Blau, weil Antwort 1 nicht zu Anfrage 3 gehört.

## Grenzen

Jede Antwortfolge bildet eine einzelne Ansicht nach. Veraltete Antworten werden verworfen. Netzwerkabbrüche und Zwischenspeicher bleiben außen vor.

## Tests ausführen

In diesem Ordner mit Node.js ab Version 20, ohne zusätzliche Pakete

```sh
node test.mjs
```

Geprüft werden unbekannte Kennungen, doppelte Antworten, schnelle Wechsel und die endgültige Farbe. Die Tests führen das eingebettete JavaScript der Demo aus und prüfen beide Sprachen mit einer vereinfachten DOM-Nachbildung.

**Asynchrone Oberflächen** · [02 Speichern während der Eingabe](../02-save-while-typing/README.md) · [03 Grenzfall · Kopiermeldung](../03-copy-feedback/README.md)
