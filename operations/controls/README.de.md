# Betriebsprüfungen unter Windows und Linux

[English](README.md) · [Dienstüberwachung](../monitoring/README.de.md)

Ein erfolgreich gestarteter Prozess, eine lesbare Sicherung und ein vollständiger Bericht brauchen jeweils eine eigene Prüfung. Diese mit KI-Unterstützung erstellten Beispiele verwenden erfundene Daten. Sie lesen weder Systemzustände noch private Dateien.

Im Verzeichnis dieser Datei mit Python ab 3.11 und für die letzten beiden Befehle mit PowerShell 7 ausführen.

```sh
python -B checks.py
python -B -m unittest -v
pwsh -NoProfile -File ./check-wsl.ps1 -Scenario Inactive
pwsh -NoProfile -File ./test-wsl.ps1
```

| Aufgabe | Entscheidung im Beispiel |
|---|---|
| Windows und WSL2 | Bei gestopptem Ubuntu entfällt die Dienstprüfung. Ein inaktiver Dienst in laufendem Ubuntu erfordert eine andere Diagnose. Fünf Szenarien laufen ohne WSL-Start. |
| OpenClaw und abhängige Dienste | Vor der Bereitschaftsprüfung zuerst die Abhängigkeit, den Prozess und die Konfigurationsversion prüfen. Bei abweichender Version meldet das Beispiel `review_config`. |
| Sicherung und Wiederherstellung | Eine temporäre SQLite-Kopie besteht den Integritätstest. Bis einschließlich 10 Uhr UTC ergeben 50 und 50 dieselbe Summe wie die erwarteten 40 und 60. Der Einzelabgleich meldet A und B. Der später angelegte Auftrag C bleibt außen vor. |
| Monitoring über MCP | Eine bereits zugeordnete Rolle darf einzelne Felder für Status, Diagnose, Verlauf und Bericht lesen. Der Test verweigert anderen Rollen und Schreibwerkzeugen den Zugriff. |
| Dokumentenfreigabe | Ohne Befund, Quelle oder Entscheidung bleibt der Export gesperrt. Der Test erfasst auch leere Inhalte. |

**Bezug zur Praxis.** Beim lokalen OpenClaw-Betrieb unter Ubuntu in WSL2 gehörten Startprüfungen, die Erneuerung von Vault-Zugriffen und die Überwachung der Konfiguration zum Ablauf. Für Betriebsdaten gab es vier lesende MCP-Werkzeuge. Ein separater Dokumentenablauf stoppte vor der Ausgabe, wenn ein Pflichtabschnitt fehlte.

[Python-Beispiel](checks.py) · [Tests](test_checks.py) · [PowerShell](check-wsl.ps1) · [Eigenständiger MCP-Server mit zwei Werkzeugen](https://github.com/matesc4/read-only-mcp-server/blob/main/README.de.md)

Die Nachbildung prüft Entscheidungen. Sie betreibt weder Vault noch einen MCP-Transport, authentifiziert keine Benutzer und erzeugt keine Dokumente. Der Kopiertest belegt keine vollständige Wiederherstellung eines laufenden Systems.
