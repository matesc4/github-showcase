import csv
import importlib.util
import io
import unittest

from web import build_report, create_app


class ReportTests(unittest.TestCase):
    def test_published_snapshot(self):
        from pathlib import Path
        root = Path(__file__).resolve().parents[1]
        html = (root / "benchmark.html").read_text(encoding="utf-8")
        pages, data = build_report()
        self.assertEqual((root / "results.csv").read_text(encoding="utf-8"), data.replace("\r\n", "\n"))
        for page in pages.values():
            self.assertIn(page[page.index("<h1>"):page.index("</h1>")], html)
            self.assertIn(page[page.index("<table>"):page.index("</table>")], html)


    def test_summary_and_download(self):
        pages, _ = build_report()
        page = pages["en"]
        self.assertIn("160 of 160 responses verified", page)
        self.assertIn("101 unchanged &middot; 59 added &middot; 0 added on retry", page)
        self.assertIn('href="/results.csv"', page)
        for median in (82, 92, 102, 112):
            self.assertIn(f"<b>{median}.0</b> ms", page)

    def test_language_links_and_german_results(self):
        pages, _ = build_report()
        self.assertIn('<html lang="en">', pages["en"])
        self.assertIn('href="/de">Deutsch</a>', pages["en"])
        page = pages["de"]
        self.assertIn('<html lang="de">', page)
        self.assertIn('href="/">English</a>', page)
        self.assertIn('href="/results.csv"', page)
        self.assertIn("160 von 160 Antworten geprüft", page)
        self.assertIn("101 unverändert &middot; 59 ergänzt &middot; 0 beim zweiten Versuch", page)
        for median in (82, 92, 102, 112):
            self.assertIn(f"<b>{median},0</b> ms", page)

    def test_export_contains_every_trial_and_its_origin(self):
        _, data = build_report()
        rows = list(csv.DictReader(io.StringIO(data)))
        self.assertEqual(len(rows), 160)
        self.assertEqual(len({(r["model"], r["trial"]) for r in rows}), 160)
        self.assertEqual(sum(r["phase"] == "warmup" for r in rows), 40)
        self.assertEqual([r["source"] for r in rows], ["checkpoint"] * 101 + ["resumed"] * 59)
        self.assertEqual(rows[101], dict(model="B", trial="26", phase="measure",
                                        reply="reply-B-26", elapsed_ms="91", source="resumed"))


@unittest.skipUnless(importlib.util.find_spec("fastapi"), "optional FastAPI")
class RouteTests(unittest.IsolatedAsyncioTestCase):
    async def test_asgi_responses_without_network(self):
        app = create_app()
        pages, data = build_report()
        for path, mime, body in [
            ("/", b"text/html", pages["en"]),
            ("/de", b"text/html", pages["de"]),
            ("/results.csv", b"text/csv", data),
        ]:
            messages = []

            async def receive():
                return {"type": "http.request", "body": b""}

            async def send(message):
                messages.append(message)

            await app({"type": "http", "method": "GET", "path": path,
                       "headers": [], "query_string": b"", "scheme": "http"}, receive, send)
            self.assertEqual(messages[0]["status"], 200)
            headers = dict(messages[0]["headers"])
            self.assertTrue(headers[b"content-type"].startswith(mime))
            if path.endswith(".csv"):
                self.assertIn(b"attachment", headers[b"content-disposition"])
            self.assertEqual(messages[1]["body"].decode(), body)
