"""Exercise the actual local gallery and assets without accessing the network."""
import hashlib
import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import urlsplit

import build_pages as site


class Pages(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.out = Path(work.name) / "site"

    def test_artifact_and_gallery(self):
        sample = ('<style></style><main><script>'
                  'let lang=new URLSearchParams(location.search).get("lang")==="en"?"en":"de";'
                  'document.documentElement.lang=lang;'
                  'guide.href=t("README.md","README.de.md");</script></main>')
        with patch.object(site, "fetch_project", return_value=sample) as download:
            site.build(site.ROOT, self.out)
        self.assertCountEqual([c.args[0] for c in download.call_args_list], site.PROJECTS)
        files = [p for p in self.out.rglob("*") if p.is_file()]
        self.assertEqual(len(files), 71)
        self.assertCountEqual([p.suffix for p in files],
                              [".html"] * 27 + [".svg"] * 30 + [".jpg", ".png", ".png", ".png", ".js", ".csv"]
                              + [".ttf"] * 5 + [".css", ".txt", ".txt"])
        gallery = (self.out / "index.html").read_text("utf-8")
        self.assertIn("const hosted = true;", gallery)
        self.assertEqual(gallery.count('<article data-group="'), 24)
        self.assertIn('href="#labs"', gallery)
        self.assertIn('href="Messung.html?lang=en"', gallery)
        appendix = (self.out / "Messung.html").read_text("utf-8")
        self.assertIn('href="index.html?lang=de#labs"', appendix)
        for text in (gallery, appendix):
            self.assertIn('href="fonts/plex.css"', text)
            self.assertIn("Linux &amp; Platform Engineer", text)
            self.assertNotRegex(text, r"(?i)mailto:|file://|[a-z]:[\\/]Users|[.]pdf|Signaturen|Vorschau")
        fonts = self.out / "fonts"
        styles = (fonts / "plex.css").read_text("utf-8")
        manifest = (fonts / "PROVENANCE.txt").read_text("utf-8")
        faces = set(re.findall(r"url\('\./([\w-]+\.ttf)'\)", styles))
        self.assertEqual(len(faces), 5)
        for name in faces | {"OFL.txt"}:
            digest = hashlib.sha256((fonts / name).read_bytes()).hexdigest()
            self.assertIn(f"SHA256 {digest}", manifest.split("\n\n" + name, 1)[1].split("\n\n", 1)[0])
        reports = "11-incident-triage/labs/index.html"
        self.assertEqual((self.out / reports).read_bytes(), (site.ROOT / reports).read_bytes())
        self.assertEqual(set(re.findall(r'data-page="([^"]+)"', gallery)),
                         {f"{demo}/index.html" for demo in site.DEMOS} | {reports, "operations/index.html", "operations/benchmark.html"})
        triage = (self.out / "11-incident-triage/index.html").read_text("utf-8")
        for section in ("gitops", "failover"):
            self.assertIn(f'href="{reports}?lang=en#{section}"', gallery)
            for lang in ("en", "de"):
                self.assertIn(f'href="labs/index.html?lang={lang}#{section}"', triage)
        self.assertEqual(set(re.findall(r'data-repo="([^"]+)"', gallery)),
                         {f"{site.GITHUB}/{repo}" for repo in site.PROJECTS})
        for page in self.out.rglob("*.html"):
            text = page.read_text("utf-8")
            for double, single in re.findall(r"""(?:src|href)=(?:"([^"]+)"|'([^']+)')""", text):
                link = double or single
                url = urlsplit(link)
                if url.scheme:
                    continue
                ref = (page.parent / url.path).resolve() if url.path else page
                self.assertIn(ref, files, f"Broken local link in {page}: {link}")
                if url.fragment:
                    self.assertIn(f'id="{url.fragment}"', ref.read_text("utf-8"),
                                  f"Broken fragment in {page}: {link}")
            if page.parent != self.out:
                self.assertIn("../index.html", text)
                self.assertNotRegex(text, r"""['"]README(?:\.de|\.en)?\.md['"]""")
        for slug, (commit, _) in site.PROJECTS.items():
            text = (self.out / "projects" / slug / "index.html").read_text("utf-8")
            auto = slug in ("linux-service-reliability-lab", "infrastructure-maintenance-preflight")
            self.assertEqual(text.count('requestedLang === "auto"'), int(auto))
            self.assertEqual(text.count('navigator.language'), int(auto))
            for lang, name in (("en", "README.md"), ("de", "README.de.md")):
                self.assertIn(f"../../index.html?lang={lang}", text)
                self.assertIn(f"{site.GITHUB}/{slug}/blob/{commit}/{name}", text)

    def test_requires_review_of_changed_project_language_logic(self):
        for slug in ("linux-service-reliability-lab", "infrastructure-maintenance-preflight"):
            with self.assertRaisesRegex(ValueError, "Review demo language selector"):
                site.web_demo("<header></header><script>document.documentElement.lang='de'</script>", slug)

    def test_kind_lab_language_links(self):
        lab = "11-incident-triage/kind-lab/"
        html = (site.ROOT / lab / "index.html").read_text("utf-8")
        base = site.SHOWCASE + lab
        self.assertEqual(re.findall(r'href="(https?://[^"]+)"', html),
                         [base + "README.md", base + "README.en.md"])
        for name, other in (("README.md", "README.en.md"), ("README.en.md", "README.md")):
            guide = (site.ROOT / lab / name).read_text("utf-8")
            self.assertIn(f"]({other})", guide.splitlines()[0])

    def test_three_entries_and_archive(self):
        html = (site.ROOT / "index.html").read_text("utf8")
        cases = html.split('<section id="labs"', 1)[1].split('</section>', 1)[0]
        archive = html.split('id="archive"', 1)[1].split('<script>', 1)[0]
        self.assertEqual(len(re.findall(r'<article\b', cases)), 3)
        self.assertEqual(archive.count("data-core"), 6)
        for page in ("operations/index.html?lang=en", "operations/index.html?lang=en#dns",
                     "operations/benchmark.html?lang=en"):
            self.assertIn(f'href="{page}"', archive)
        self.assertIn("24 work samples", archive)
        self.assertIn("24 Arbeitsproben", archive)
        self.assertEqual(archive.count('data-group="operations" data-core'), 3)
        tables = [(site.ROOT / name).read_text("utf8").split("| --- | --- | --- |", 1)[1].split("\n\n", 1)[0]
                  for name in ("README.md", "README.de.md")]
        self.assertLess(archive.index("linux-service-reliability-lab"),
                        archive.index("infrastructure-maintenance-preflight"))
        for content in (cases, *tables):
            self.assertLess(content.index("11-incident-triage/kind-lab/"),
                            content.index("operations/monitoring"))
            self.assertLess(content.index("operations/monitoring"),
                            content.index("linux-service-reliability-lab"))
        for section in (cases, archive):
            self.assertIn('data-lab href=', section)
        self.assertEqual(html.count('id="diagram"'), 1)
        self.assertLess(html.index(cases), html.index('id="gitops"'))
        self.assertLess(html.index('id="gitops"'), html.index('id="diagram"'))
        self.assertLess(html.index('id="diagram"'), html.index('id="archive"'))
        self.assertEqual(re.findall(r'<button type="button" data-step="(\d)"', html), list("01234"))
        self.assertLess(html.index('id="archive"'), html.index('<details class="topics">'))
        self.assertIn('README.md#beobachtetes-ergebnis', html)
        self.assertIn('README.en.md#observed-result', html)
        self.assertEqual(html.count('<article data-group="screen">'), 3)
        self.assertEqual(html.count('<article data-group="algorithm">'), 1)
        self.assertEqual(html.count('<article data-group="data">'), 6)
        self.assertIn("09:14:16", html)
        self.assertNotRegex(html, r"cfg-a|cfg-b")

    def test_featured_kubernetes_evidence(self):
        lab = site.ROOT / "11-incident-triage" / "kind-lab"
        run = json.loads((lab / "run-27.json").read_text("utf8"))
        html = (site.ROOT / "index.html").read_text("utf8")
        featured = html.split('<section id="labs"', 1)[1].split('</article>', 1)[0]
        self.assertIn("actions/runs/51946094602/job/160607299244", featured)
        self.assertIn("11-incident-triage/kind-lab/run.mjs", featured)
        self.assertIn("Drei Messpunkte", featured)
        self.assertIn("Three checkpoints", featured)
        rows = re.findall(r"<tr[^>]*>(.*?)</tr>", featured.split("<tbody>", 1)[1])
        self.assertEqual(len(rows), 3)
        for row, phase, probe in zip(rows, ("baseline", "regression", "rollback"),
                                     ("/healthz", "/missing", "/healthz")):
            count_key = "oldReadyEndpoints" if phase == "regression" else "readyEndpoints"
            self.assertEqual(re.findall(r"<td>(.*?)</td>", row),
                             [probe, str(run[phase][count_key]), run[phase]["http"]])

    def test_refuses_stale_output(self):
        self.out.mkdir()
        with self.assertRaises(FileExistsError):
            site.build(site.ROOT, self.out)

    def test_refuses_unexpected_project_bytes(self):
        with patch("urllib.request.urlopen") as get:
            response = get.return_value.__enter__.return_value
            response.geturl.side_effect = lambda: get.call_args.args[0]
            response.read.return_value = b"unreviewed"
            with self.assertRaises(ValueError):
                site.fetch_project(next(iter(site.PROJECTS)))

    def test_rejects_symlink_source(self):
        root = self.out.parent.resolve()
        target = root / "other.html"
        target.write_text("unrelated", encoding="utf-8")
        try:
            (root / "index.html").symlink_to(target)
        except OSError:
            self.skipTest("Symlink creation unavailable")
        with self.assertRaises(ValueError):
            site.read_public(root, "index.html")
