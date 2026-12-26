# Fünf Betriebsprüfungen für Windows und Linux

[English](README.md) · [Dienstüberwachung](../monitoring/README.de.md)

Wie unterscheide ich ein gestopptes Ubuntu von einem inaktiven Dienst? Woran erkenne ich eine fehlerhafte Wiederherstellung trotz korrekter Gesamtsumme? Diese mit KI-Unterstützung erstellten Proben greifen Fragen aus dem lokalen OpenClaw-Betrieb unter Ubuntu in WSL2 auf. Die Standardtests verwenden erfundene Daten, temporäre Dateien und einen lokalen HTTP-Dienst.

## Standardlauf

Im Verzeichnis dieser Datei mit Python ab 3.11 und für die letzten beiden Befehle mit PowerShell 7 ausführen. Dafür sind weder Zusatzpakete noch eine WSL-Installation erforderlich.

```sh
python -B checks.py
python -B -m unittest -v
pwsh -NoProfile -File ./check-wsl.ps1 -Scenario Inactive
pwsh -NoProfile -File ./test-wsl.ps1
```

[Prüflogik](decisions.py) · [Unit-Tests](test_checks.py) · [Integrationstests](test_integration.py) · [PowerShell-Tests](test-wsl.ps1)

### 1. Ubuntu und Dienststatus

[check-wsl.ps1](check-wsl.ps1) unterscheidet fünf Szenarien. Acht weitere Tests simulieren die Befehlsausgaben für [Registrierung, Laufzustand und systemd](wsl-status.ps1). Bei fehlendem, gestopptem oder nicht eindeutig als laufend erkanntem Ubuntu entfällt der Dienstbefehl.

Nur der folgende optionale Befehl liest den Zustand des eigenen Windows-Systems. Er setzt eine laufende Distribution namens `Ubuntu` mit systemd voraus. `cron.service` ist ein Beispiel.

```powershell
pwsh -NoProfile -File ./check-wsl.ps1 -Live -Service cron.service
```

Das Skript prüft zuerst die Registrierung und dann `wsl.exe --list --running --quiet`. Nur bei einem Treffer ruft es `systemctl show` auf. Die beiden Schritte sind getrennt. Wird Ubuntu genau dazwischen beendet, kann der Dienstaufruf die Distribution erneut starten. Während eines parallelen Herunterfahrens nur die Simulation verwenden.

### 2. OpenClaw-Startdiagnose

[startup.py](startup.py) startet einen HTTP-Testdienst auf einem freien Port von `127.0.0.1`. Das Protokoll zeigt die eingegangenen Anfragen. Bei fehlender Abhängigkeit endet die Prüfung nach `/dependency`. Ein inaktiver Prozess oder eine unbekannte oder abweichende Konfigurationsversion stoppt sie nach `/status`. Erst danach beantwortet `/ready` die Frage nach der Einsatzbereitschaft mit HTTP 200 oder 503. Die Pfade gehören zum Testdienst. OpenClaw, Vault und private Konfigurationen bleiben außen vor.

### 3. Vier Leseabfragen über MCP

Der Standardlauf prüft die erlaubten Felder und die vorgegebene Rolle. Für den optionalen Protokolltest das Python-SDK einmal mit Internetzugang in einer separaten virtuellen Umgebung installieren. Danach läuft der Test offline.

```sh
python -m pip install "mcp==1.30.0"
python -B probe_stdio.py
```

[Der Client](probe_stdio.py) startet [den Server](mcp_probe.py) als Unterprozess. Nach `initialize` und `tools/list` prüft er mit `tools/call` die Antworten von `status`, `diagnostics`, `history` und `report`. Für `write` erwartet er eine Fehlermeldung. Die Rolle ist fest vorgegeben. Die Probe authentifiziert keine Benutzer.

[Eigenständiger MCP-Server mit zwei Werkzeugen](https://github.com/matesc4/read-only-mcp-server/blob/main/README.de.md)

### 4. Dokumentenfreigabe

[checks.py](checks.py) verlangt Befund, Quelle und die ausdrückliche Entscheidung `approve`. Bei `hold` oder fehlenden Angaben entsteht keine Datei. Nach der Freigabe erzeugt die Probe einen UTF-8-Bericht und liest ihn wieder ein. Vorhandene Dateien bleiben unverändert. Die Entscheidung ist ein Testwert, eine Identitätsprüfung findet hier nicht statt.

### 5. SQLite-Wiederherstellung

[Die Wiederherstellungsprobe](checks.py) sichert eine Beispieldatenbank, stellt sie in einem neuen Verzeichnis wieder her und öffnet die Zieldatei erneut schreibgeschützt. Erst nach `PRAGMA integrity_check` folgt der Einzelabgleich. Bis einschließlich 10 Uhr UTC ergeben 50 und 50 dieselbe Summe wie die erwarteten 40 und 60. Der Test meldet trotzdem A und B. C kam eine Sekunde später. Fehlende Schlüssel und `NULL` gelten als Abweichungen. Ein weiterer Test entfernt die Sicherung vor dem erneuten Öffnen der Zieldatei.

Nach dem Lauf werden die temporären Dateien entfernt. Die Probe umfasst eine einzelne SQLite-Datenbank. Sie belegt keine vollständige Systemwiederherstellung.
