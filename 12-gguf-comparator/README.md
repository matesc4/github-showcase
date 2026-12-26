**Deutsch** · [English](README.en.md) · [Alle Beispiele](https://matesc4.github.io/github-showcase/?lang=de#labs)

# GGUF: Gleicher Tokenizer, andere Vorlage?

Quantisierungsvarianten können verschiedene Begleitdaten enthalten. Diese Arbeitsprobe zeigt Unterschiede zweier Gruppen ohne Modellstart: Tokenizer-Metadaten und Chat-Vorlagen. Ein Vergleich wird nur bei vollständig gelesener Metadatensektion ausgegeben.

![Tokenizer stimmt überein, Vorlage weicht ab](preview.de.svg)

[Demo im Browser öffnen](https://matesc4.github.io/github-showcase/12-gguf-comparator/index.html?lang=de)

Für die Offline-Demo das Portfolio entpacken und `12-gguf-comparator/index.html` im Browser öffnen.

1. **Felder umsortiert:** Q4 und Q8 stimmen in beiden Gruppen überein, trotz anderer Reihenfolge und anderer fiktiver Namensangabe.
2. **Andere Vorlage:** nur die Chat-Vorlage weicht ab.
3. **Tokens umsortiert:** nur die Tokenizer-Gruppe weicht ab; die Reihenfolge im Array bleibt relevant.
4. **Vorlage fehlt:** fehlt ist weder leer noch identisch.
5. **Datei gekürzt:** der Vergleich stoppt ganz, selbst wenn relevante Felder schon gelesen wurden.

## Technische Umsetzung

Die Daten werden im Browser als künstliche GGUF-v3-Metadatenpräfixe mit null Tensoren erzeugt. Sie enthalten erfundene Token und nie ausgeführte Spielzeugtexte. Grundlage für den unabhängig geschriebenen Leser sind die [öffentliche GGUF-Spezifikation und ihre Metadatentypen](https://github.com/ggml-org/ggml/blob/master/docs/gguf.md).

* Gruppenzuordnung: `tokenizer.chat_template` und `tokenizer.chat_template.*` bilden die Gruppe Vorlage; restliche `tokenizer.*`-Felder bilden die Gruppe Tokenizer.
* Versioniertes Anzeigeformat `gguf-metadata-v1/fnv1a32`: Standard-FNV-1a mit 32 Bit über UTF-8-Kennung (Schema, Doppelpunkt, Gruppenname, Nullbyte), dann die lexikographisch nach ASCII-Schlüssel sortierten vollständigen GGUF-Einträge (Schlüssellänge, Schlüssel, Typ, typisierte Wertbytes). Dies ist keine kryptographische oder kollisionssichere Prüfsumme. Die Vergleichsentscheidung basiert auf direkter Bytegleichheit, nicht auf Prüfsummen.
* Einseitig fehlende Schlüssel werden einzeln aufgeführt; auch beidseitig leere Gruppen gelten ausdrücklich nicht als Übereinstimmung.
* Der Leser begrenzt Präfixe auf 32 MiB, Einträge auf 4.096, Schlüssellänge auf 255 Byte, Zeichenketten auf 16 MiB, die gesamte Array-Elementzahl auf 2 Mio. sowie Array-Verschachtelung auf vier Ebenen. 64-Bit-Anzahlen werden vor der Umwandlung geprüft; ungültige UTF-8-Folgen, doppelte Schlüssel, unbekannte Typen, ungültige Booleans und abgeschnittene Werte werden abgelehnt.

## Kleines CLI-Werkzeug

Mit Node.js ab Version 22, ohne zusätzliche Pakete:

~~~sh
node compare.mjs LEFT.gguf RIGHT.gguf
node --test test.mjs
~~~

Das CLI liest nur bis zu 32 MiB vom Anfang jeder lokal gewählten regulären Datei. Es druckt ausschließlich Gruppenstatus, Prüfsummen und abweichende bzw. fehlende Metadatenschlüssel (keine Werte). Fehler ergeben keine Teilvergleichsdaten. Die Tests erzeugen kleine synthetische Dateien, prüfen den CLI-Einstieg und bilden die Offline-Oberfläche in beiden Sprachen nach.

## Abgrenzung

Nur Little-Endian-GGUF v2/v3 als begrenzter Metadatenleser. Big-Endian, vollständige Tensor- und Dateivalidierung, Shards und größere Präfixe sind nicht abgedeckt. Metadaten werden als typisierte Bytes verglichen, semantisch äquivalente aber anders kodierte Werte können abweichen. Unbekannte bzw. außerhalb des ausgewählten Namensraums liegende Schlüsselsemantik sowie externe Templates und Laufzeiteinstellungen werden nicht interpretiert. Ein Treffer ist kein Nachweis identischer Gewichte, gleicher Herkunft oder Laufzeitausgaben und keine Freigabe für Benchmarks. Kein Modell wird geladen.

## Rückgabewerte für CI

`node compare.mjs --strict links.gguf rechts.gguf` liefert dasselbe JSON wie der Standardmodus. Ohne `--strict` beendet jeder vollständige Vergleich den Lauf mit 0. Für Dateinamen mit führendem `--` einen Pfad wie `./--datei.gguf` angeben.

| Ergebnis | Standard | `--strict` |
|---|---|---|
| Beide Gruppen stimmen überein | 0 | 0 |
| Geänderter Wert oder Typ | 0 | 3 |
| Schlüssel auf einer Seite oder ganze Gruppe auf beiden Seiten fehlt | 0 | 4 |
| Datei unlesbar, unvollständig, ungültig oder über dem Leselimit | 1 | 1 |
| Falscher Aufruf | 2 | 2 |

Fehlende Daten haben Vorrang vor abweichenden Werten. Bei 1 oder 2 gibt es kein JSON.
