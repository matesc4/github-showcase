"""Exercise the actual local gallery and assets without accessing the network."""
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
        sample = ('<style></style><main><script>document.documentElement.lang=lang;'
                  'guide.href=t("README.md","README.de.md");</script></main>')
        with patch.object(site, "fetch_project", return_value=sample) as download:
            site.build(site.ROOT, self.out)
        self.assertCountEqual([c.args[0] for c in download.call_args_list], site.PROJECTS)
        files = [p for p in self.out.rglob("*") if p.is_file()]
        self.assertEqual(len(files), 56)
        self.assertCountEqual([p.suffix for p in files],
                              [".html"] * 23 + [".svg"] * 30 + [".jpg", ".png", ".js"])
        gallery = (self.out / "index.html").read_text("utf-8")
        self.assertIn("const hosted = true;", gallery)
        self.assertEqual(gallery.count('<article data-group="'), 21)
        reports = "11-incident-triage/labs/index.html"
        self.assertEqual((self.out / reports).read_bytes(), (site.ROOT / reports).read_bytes())
        self.assertEqual(set(re.findall(r'data-page="([^"]+)"', gallery)),
                         {f"{demo}/index.html" for demo in site.DEMOS} | {reports})
        triage = (self.out / "11-incident-triage/index.html").read_text("utf-8")
        for section in ("gitops", "failover"):
            self.assertIn(f'href="{reports}?lang=en#{section}"', gallery)
            for lang in ("en", "de"):
                self.assertIn(f'href="labs/index.html?lang={lang}#{section}"', triage)
        self.assertEqual(set(re.findall(r'data-repo="([^"]+)"', gallery)),
                         {f"{site.GITHUB}/{repo}" for repo in site.PROJECTS})
        for page in self.out.rglob("index.html"):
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
            for lang, name in (("en", "README.md"), ("de", "README.de.md")):
                self.assertIn(f"../../index.html?lang={lang}", text)
                self.assertIn(f"{site.GITHUB}/{slug}/blob/{commit}/{name}", text)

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
