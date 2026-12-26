**Deutsch** · [English](README.en.md) · [Alle Arbeitsproben](../README.de.md)

# Widersprüche im Bericht prüfen

## Störungsbericht · INC-042

Der erfundene Bericht nennt 09:14:00 UTC als ersten erfolgreichen externen Abruf nach dem Neustart. Welche Messquelle kann das belegen?

| UTC | Quelle | Beobachtung |
|---|---|---|
| 09:14:00 | Prozesslog | Neustart abgeschlossen |
| 09:14:06 | Externe Probe | `GET /catalog` ergibt HTTP 503 |
| 09:14:16 | Externe Probe | `GET /catalog` ergibt HTTP 200 |

Bei synchronen Uhren und vollständigem Protokoll zählt für diese Aussage der erste erfolgreiche **externe Abruf um 09:14:16 UTC**. Das Prozesslog bestätigt nur den Neustart. Der genaue Zeitpunkt der Wiederherstellung zwischen zwei Messungen bleibt offen. In der [Demo](index.html?lang=de) kannst du die Quelle prüfen und die Korrektur zurücknehmen.

## Zweiter Fall · Materialkosten

Ein Projektbericht geht zur Freigabe. Die Zahlen in der Materialliste ergeben eine stimmige Summe. Kann der Bericht trotzdem einen Fehler enthalten?

**[Portfolio als ZIP herunterladen](https://github.com/matesc4/github-showcase/archive/refs/heads/main.zip)** · Entpacke das Archiv, öffne die oberste `index.html` und wähle **DE**. Die Demo läuft offline.

## Der Fall

Der erfundene Projektbericht *Neues Licht im Leseraum* beschreibt einen abgeschlossenen Auftrag. Für die Prüfung gilt die freigegebene Materialliste als verbindlich.

> **Zusammenfassung**  
> Die Materialkosten für den gesamten Auftrag betragen **1.480,00 €**.

**Freigegebene Materialliste**

| Position | Betrag |
|---|---:|
| 6 Leseleuchten | 960,00 € |
| 2 Lichtschienen | 580,00 € |
| 6 Montagesets | 300,00 € |
| **Materialkosten gesamt** | **1.840,00 €** |

Welche Stelle würdest du ändern? In der Demo kannst du deine Einschätzung abgeben, beide Fundstellen vergleichen und die überarbeitete Fassung ansehen.

<details>
<summary>Auflösung und Begründung</summary>

![Die Zusammenfassung liegt 360 Euro unter der freigegebenen Summe.](preview.de.svg)

Die Zusammenfassung nennt **360,00 € zu wenig**. Beide Angaben betreffen die gesamten Materialkosten desselben Auftrags. Die drei Positionen ergeben zusammen 1.840,00 €. Dieser Betrag steht auch in der freigegebenen Liste.

Daher ändert sich nur die Zusammenfassung von **1.480,00 €** auf **1.840,00 €**. Ohne eine verbindliche Quelle könnte man den Widerspruch benennen, müsste die richtige Zahl aber zunächst klären.

</details>

## Was die Arbeitsprobe zeigt

Ein nachvollziehbarer Prüfhinweis führt zu beiden Fundstellen, erklärt die Abweichung und begründet die kleinste nötige Korrektur. Das Original lässt sich jederzeit wieder aufrufen.

Alle Texte, Beträge, Hinweise und Fassungen sind für dieses Beispiel vorbereitet. Die Seite berechnet die Summen in Cent und wechselt zwischen diesen Ansichten. Sie führt keine automatische Dokumentenprüfung aus, verwendet keine KI und überträgt keine Daten.

## Interaktion testen

Mit Node.js ab Version 20 führt `node --test test.mjs` den eingebetteten Code in einer vereinfachten Nachbildung der Seite aus. Der Test prüft beide Sprachen ohne Netzwerkzugriff.
