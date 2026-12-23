# Security policy · Sicherheitsrichtlinie

## Reporting a vulnerability

Please use GitHub's [private vulnerability reporting form](https://github.com/matesc4/github-showcase/security/advisories/new) if available, with affected file/version, reproduction steps using synthetic data, and impact. If private reporting is unavailable, open a public issue asking for a private contact **without** disclosing vulnerability details. Do not post credentials, private data or exploit details publicly. The [GitHub reporting guide](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately) explains this process.

## Known dependency advisory

The optional photo tool pins [Pillow 13.0.0](local-photo-prep/requirements.txt), which is affected by [CVE-2026-137940](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9). The Pillow team [merged a fix](https://github.com/python-pillow/Pillow/pull/10641) and names 13.1.0 as the fixed version. On 23 December 2026 the latest release on [PyPI](https://pypi.org/project/pillow/) was still 13.0.0, and the [GitHub Advisory Database](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) listed no patched release.

The [decoder](local-photo-prep/photo.py) accepts only JPEG and PNG. It does not use the affected `ImageMath` operations. [Tests](local-photo-prep/test_photo.py) check that TIFF content is rejected even with a JPEG or PNG filename. This limits exposure in the example. The installed library remains affected.

Use trusted test images only. The offline slider needs no Python installation. Once a stable release containing the fix is available on PyPI, update the version pin, run the [photo tests](local-photo-prep/README.en.md) and review the CI results before updating this notice.

## Meldung einer Schwachstelle

Bitte das [private GitHub-Meldeformular](https://github.com/matesc4/github-showcase/security/advisories/new) verwenden, sofern verfügbar. Betroffene Datei/Version, Nachstellung mit erfundenen Daten und Auswirkung angeben. Falls die private Meldung nicht verfügbar ist, nur öffentlich nach einem privaten Kontakt fragen; keine Schwachstellendetails, Zugangsdaten oder privaten Inhalte veröffentlichen.

## Bekannter Sicherheitshinweis zu Pillow

Der optionale Bildhelfer verwendet [Pillow 13.0.0](local-photo-prep/requirements.txt). Diese Version ist von [CVE-2026-137940](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9) betroffen. Das Pillow-Team hat die [Korrektur übernommen](https://github.com/python-pillow/Pillow/pull/10641) und nennt 13.1.0 als korrigierte Version. Am 23. Dezember 2026 war auf [PyPI](https://pypi.org/project/pillow/) weiterhin 13.0.0 die neueste Veröffentlichung. Die [GitHub Advisory Database](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) führte zu diesem Zeitpunkt noch keine korrigierte Version auf.

Der [Bildhelfer](local-photo-prep/photo.py) akzeptiert nur JPEG und PNG und verwendet die betroffenen `ImageMath`-Operationen nicht. [Tests](local-photo-prep/test_photo.py) prüfen, dass er TIFF-Inhalte auch bei einer JPEG- oder PNG-Dateiendung ablehnt. Diese Beschränkung gilt für das Beispiel. Die installierte Bibliothek bleibt betroffen.

Verwende nur vertrauenswürdige Testbilder. Der Offline-Vergleich funktioniert ohne Python. Sobald eine stabile Version mit der Korrektur auf PyPI verfügbar ist, die Versionsangabe aktualisieren, die [Bildtests](local-photo-prep/README.md) ausführen und die CI-Ergebnisse prüfen. Erst dann diesen Hinweis anpassen.
