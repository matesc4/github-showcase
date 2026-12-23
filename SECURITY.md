# Security policy · Sicherheitsrichtlinie

## Reporting a vulnerability

Please use GitHub's [private vulnerability reporting form](https://github.com/matesc4/github-showcase/security/advisories/new) if available, with affected file/version, reproduction steps using synthetic data, and impact. If private reporting is unavailable, open a public issue asking for a private contact **without** disclosing vulnerability details. Do not post credentials, private data or exploit details publicly. The [GitHub reporting guide](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately) explains this process.

## Known dependency advisory

The optional image helper currently pins Pillow 13.0.0. [CVE-2026-137940 / GHSA-rr9w-vmjp-9cg9](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) affects this version; as checked on 23 December 2026 no fixed release was listed. The helper accepts JPEG and PNG only and does not call ImageMath; the reported vulnerable path is outside the helper's current use. This is a scope limitation, **not** a library patch. See the [image helper guide](local-photo-prep/README.en.md). Use synthetic or trusted inputs, and review the advisory before installing or sharing the tool.

## Meldung einer Schwachstelle

Bitte das [private GitHub-Meldeformular](https://github.com/matesc4/github-showcase/security/advisories/new) verwenden, sofern verfügbar. Betroffene Datei/Version, Nachstellung mit erfundenen Daten und Auswirkung angeben. Falls die private Meldung nicht verfügbar ist, nur öffentlich nach einem privaten Kontakt fragen; keine Schwachstellendetails, Zugangsdaten oder privaten Inhalte veröffentlichen.

Der optionale Bildhelfer verwendet Pillow 13.0.0; die oben verlinkte Meldung betrifft diese Version und hatte am 23. Dezember 2026 noch keinen gelisteten Patch. Der Helfer akzeptiert ausschließlich JPEG und PNG und verwendet kein ImageMath. Dies ist eine Abgrenzung des Codepfads, keine Behebung in der Bibliothek. Siehe [Anleitung auf Deutsch](local-photo-prep/README.md). Nur künstliche oder vertrauenswürdige Eingaben verwenden und die Meldung vor Installation bzw. Weitergabe prüfen.
