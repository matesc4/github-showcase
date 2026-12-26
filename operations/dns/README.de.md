# Wie lange dauert der Wechsel zum zweiten DNS-Server?

[English](README.md)

Eine erfolgreiche Namensauflösung kann eine Sekunde Wartezeit verbergen. Für die Diagnose lohnt es sich, den Grund für den Abbruch des ersten Versuchs und die Zeit bis zur gültigen Ersatzantwort gemeinsam zu erfassen.

## Befund aus dem früheren Labor

In einem isolierten Linux-Labor liefen zwei dnsmasq-Instanzen in getrennten Netzwerk-Namensräumen. Wenn der erste Dienst keine Antwort schickte, dauerte der Wechsel rund eine Sekunde. Alle zwölf Wechsel in diesem Fall gelangen. Bei gestopptem Dienst dauerte der Wechsel rund eine Millisekunde. Diese Werte gelten für den damaligen Aufbau. Die ursprünglichen Messdaten und die Konfiguration bleiben privat.

## Vereinfachter Versuch zum Nachstellen

Im aktuellen Verzeichnis mit Python ab 3.10 und der Standardbibliothek ausführen.

```sh
python -B -m unittest -v
python -B dns_lab.py
```

Das Programm baut zwei TCP-Verbindungen zu eigenen Testservern auf 127.0.0.1 auf. Das Betriebssystem weist die temporären Ports zu. Der Client fragt den A-Eintrag für `probe.test` ab und prüft die gesamte DNS-Antwort einschließlich der Adresse `192.0.2.7`. Der Versuch läuft offline ohne Administratorrechte. Er nutzt den Systemresolver nicht und ändert keine DNS-Einstellungen.

## Messwerte einordnen

Ein lokaler Durchlauf dieses Python-Beispiels unter Windows mit Python 3.13 ergab folgende Zeiten.

| Fall | Erster Versuch | Antwort von | Dauer |
| --- | --- | --- | ---: |
| healthy | Gültige Antwort | Erstserver | 0,12 ms |
| silent | Eingestellte Wartezeit von 1 s abgelaufen | Ersatzserver | 1.007,53 ms |
| stop | Gegenstelle schließt nach Empfang der Anfrage die Verbindung (EOF) | Ersatzserver | 0,26 ms |

Die Messung beginnt unmittelbar vor dem ersten Senden und endet mit der Prüfung der gültigen Antwort. Beide Verbindungen stehen zu Beginn bereits. Bei Zeitüberschreitung oder Verbindungsende fragt der Client einmal den Ersatzserver. Eine falsche Adresse führt zum Prüffehler. Die Tests verkürzen die Wartezeit für den Fall ohne Antwort und prüfen beim Verbindungsende das Signal ohne feste Zeitvorgabe.

Das Schließen der Verbindung bildet einen für den Client erkennbaren Ausfall nach. Der Versuch umfasst weder einen echten dnsmasq-Stopp noch UDP-Paketverlust, Verbindungsaufbau oder die Wiederholungsstrategie des Betriebssystems. Die eine Sekunde gibt der Testclient vor. Bei langsamer Namensauflösung empfiehlt es sich, erst beide Server einzeln zu prüfen und dann den gesamten Ablauf mit dem tatsächlich eingesetzten Client zu messen.

Beispiel, Tests und Dokumentation entstanden mit KI-Unterstützung.
