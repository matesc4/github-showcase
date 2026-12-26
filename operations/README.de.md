# Betrieb im eigenen Linux-Labor

[English](README.md) · [Zurück zur Übersicht](../README.de.md)

Das private System läuft unter Ubuntu in WSL2. Die Beispiele zeigen mit neuen Testdaten, wie sich Beobachtungen aus diesem System überprüfen lassen. Die Beschreibungen trennen die ursprünglichen Versuche von den öffentlich ausführbaren Modellen. Codex und OpenClaw unterstützten die Umsetzung und die Tests.

| Ausgangslage | Prüfung |
| --- | --- |
| [Linux, systemd, Prometheus und Grafana](monitoring/README.de.md) | Was unterscheidet HTTP 503 von einer fehlenden Messung? |
| [DNS-Ausfall](dns/README.de.md) | Warum dauert der Wechsel zum Ersatzserver bei einer ausbleibenden Antwort länger? |
| [Modellvergleich mit SQLite und FastAPI](benchmark/README.de.md) | Wie bleiben beim Wiederanlauf die ersten 101 von 160 Datensätzen erhalten? |
| [Rücksicherung und Stichtag](controls/README.de.md) | Welche zwei falschen Datensätze bleiben trotz korrekter Summe verborgen? |
| [OpenClaw und Dienststart](controls/startup.py) | Wann braucht ein aktiver Prozess eine weitere Konfigurationsprüfung? |
| [Lesende MCP-Abfragen](controls/probe_stdio.py) | Welche Betriebsdaten darf die zugewiesene Rolle lesen? |
| [Dokumentenausgabe](controls/README.de.md) | Was passiert, wenn die Entscheidungsgrundlage fehlt? |
| [Windows und WSL](controls/check-wsl.ps1) | Ist Ubuntu gestoppt oder nur ein einzelner Dienst inaktiv? |

[Wiederanlauf und CSV](https://matesc4.github.io/github-showcase/operations/benchmark.html?lang=de) · [Integrationstest mit Grafana](monitoring/README.de.md) · [Anleitung für MCP und WSL](controls/README.de.md)

Für die Python-Tests im Hauptverzeichnis mit Python ab 3.11 `python -B -m unittest discover -s scripts -p test_operations.py` ausführen. Die lokale FastAPI-Ansicht und der MCP-Test benötigen Zusatzpakete. PowerShell und der Monitoring-Integrationstest laufen separat.
