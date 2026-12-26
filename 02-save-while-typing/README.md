**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Weiterschreiben, während gespeichert wird?

Du sendest „Alpha“ und tippst vor der Antwort „Beta“. Bei einem pauschalen „Gespeichert“ könntest du den Editor schließen und die letzte Änderung verlieren.

![Der Editor sendet Alpha, behält Beta und erhält eine Bestätigung nur für Alpha.](preview.de.svg)

## So funktioniert es

Jede Eingabe erhöht die Versionsnummer, auch wenn erneut derselbe Text entsteht. Beim Senden werden Text, Version und Anfragekennung festgehalten. Die Antwort gilt nur für diese Fassung. Der geschützte Editor führt die höchste bestätigte Version getrennt vom aktuellen Entwurf.

## Lokal ausprobieren

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline. [Quelltext](index.html)

1. **Zum Anfang** wählen. Die erste Eingabe legt Version 1 mit „Alpha“ an.
2. **Senden** und danach **Beta tippen** auswählen. Die Bestätigung steht noch aus.
3. **Bestätigen** wählen. In der ersten Ansicht geht „Beta“ verloren. In der zweiten ist Version 1 bestätigt und „Beta“ noch ungespeichert. **Beta speichern** bestätigt dort Version 2.

## Grenzen

Das Beispiel nimmt einen Editor und einen Dienst an, der bestätigte Versionen nicht zurücksetzt. Änderungen auf mehreren Geräten und dauerhafte Speicherung liegen außerhalb der Demo.

## Tests ausführen

In diesem Ordner mit Node.js ab Version 20, ohne zusätzliche Pakete

```sh
node test.mjs
```

Die Tests prüfen alte und doppelte Bestätigungen, vertauschte Antworten und identischen Text in verschiedenen Versionen. Die Tests führen das eingebettete JavaScript der Demo aus und prüfen beide Sprachen mit einer vereinfachten DOM-Nachbildung.

**Asynchrone Oberflächen** · [01 Späte Antworten](../01-late-responses/README.md) · [03 Grenzfall · Kopiermeldung](../03-copy-feedback/README.md)
