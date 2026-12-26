"""Optional local view. The report and CSV builders need only standard Python."""
import csv
import io
import sqlite3
from contextlib import closing

from recovery import PLAN, checkpoint, inspect_rows, resume, summarize


def build_report():
    with closing(sqlite3.connect(":memory:")) as db:
        original = checkpoint(db)
        added = resume(db, original)
        retry = resume(db, original)
        rows = inspect_rows(db, original, complete=True)

    export = io.StringIO(newline="")
    writer = csv.writer(export)
    writer.writerow(("model", "trial", "phase", "reply", "elapsed_ms", "source"))
    for key in PLAN:
        source = "checkpoint" if key in original else "resumed"
        writer.writerow((*rows[key], source))

    pages = {lang: render(rows, len(original), added, retry, lang) for lang in ("en", "de")}
    return pages, export.getvalue()


def render(rows, kept, added, retry, lang):
    if lang == "de":
        title = "Wiederanlauf prüfen | Synthetischer Testlauf"
        switch = '<a lang="en" hreflang="en" href="/">English</a>'
        label = "SYNTHETISCHER TESTLAUF / WIEDERANLAUF"
        heading = f"{len(rows)} von {len(PLAN)} Antworten geprüft"
        counts = f"{kept} unverändert &middot; {added} ergänzt &middot; {retry} beim zweiten Versuch ergänzt"
        caption = "Simulierte Antwortzeit je Modell"
        columns = ("Modell", "Aufwärmrunden", "Messungen", "Median")
        note = ("Die Aufwärmrunden zählen beim Median nicht mit. Alle Zeitwerte sind erfunden. "
                "Die Prüfung erfasst nur die Integrität und Vollständigkeit der Daten.")
        download = f"Alle {len(rows)} Zeilen herunterladen (CSV)"
    else:
        title = "Recovery audit | Synthetic run"
        switch = '<a lang="de" hreflang="de" href="/de">Deutsch</a>'
        label = "SYNTHETIC RUN / RECOVERY AUDIT"
        heading = f"{len(rows)} of {len(PLAN)} responses verified"
        counts = f"{kept} unchanged &middot; {added} added &middot; {retry} added on retry"
        caption = "Simulated latency by model"
        columns = ("Model", "Warm-ups", "Measured", "Median")
        note = ("Medians exclude warm-ups. All timings are invented. The audit checks record "
                "integrity and coverage only.")
        download = f"Download all {len(rows)} rows (CSV)"

    def format_ms(value):
        text = f"{value:.1f}"
        return text.replace(".", ",") if lang == "de" else text

    headers = "".join(f'<th scope="col">{name}</th>' for name in columns)
    results = "".join(
        f'<tr><th scope="row">{model}</th><td>{warm}</td><td>{measured}</td>'
        f'<td><b>{format_ms(latency)}</b> ms</td></tr>'
        for model, warm, measured, latency in summarize(rows)
    )
    return f"""<!doctype html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>
body {{margin:0; background:#f3f6f5; color:#152e32; font:1rem/1.55 system-ui}}
main {{max-width:45rem; margin:6vh auto; padding:1rem}}
header {{display:flex; align-items:center; justify-content:space-between; gap:1rem}}
header a {{color:#126150; background:white; padding:.45rem .7rem}}
header a:hover {{color:white}}
small {{color:#146352; letter-spacing:.13em; font-weight:700}}
h1 {{font-size:clamp(1.7rem,5vw,2.7rem); line-height:1.15; margin:.6rem 0}}
table {{width:100%; border-collapse:collapse; background:white;
font-size:clamp(.8rem,3vw,1rem); font-variant-numeric:tabular-nums}}
caption {{text-align:left; font-weight:700; padding:1rem 0 .4rem}}
th {{hyphens:auto; overflow-wrap:anywhere}}
th, td {{padding:.85rem .35rem; border-bottom:1px solid #d3dddb; text-align:right}}
tr th:first-child {{text-align:left; padding-left:.7rem}}
tr :last-child {{padding-right:.7rem}}
a {{display:inline-block; padding:.7rem 1rem; color:white; background:#126150;
border-radius:.4rem; font-weight:600; text-decoration:none}}
a:hover {{background:#0b4539}}
</style></head>
<body><main>
<header><small>{label}</small>{switch}</header>
<h1>{heading}</h1>
<p>{counts}</p>
<table><caption>{caption}</caption>
<thead><tr>{headers}</tr></thead>
<tbody>{results}</tbody></table>
<p>{note}</p>
<a href="/results.csv" download>{download}</a>
</main></body></html>"""


def create_app():
    from fastapi import FastAPI
    from fastapi.responses import HTMLResponse, Response

    app = FastAPI(openapi_url=None)
    pages, data = build_report()

    @app.get("/")
    async def index():
        return HTMLResponse(pages["en"])

    @app.get("/de")
    async def german():
        return HTMLResponse(pages["de"])

    @app.get("/results.csv")
    async def export():
        return Response(data, media_type="text/csv", headers={
            "Content-Disposition": 'attachment; filename="synthetic-results.csv"'
        })

    return app


if __name__ == "__main__":
    try:
        import uvicorn
        application = create_app()
    except ModuleNotFoundError as exc:
        raise SystemExit("Install fastapi and uvicorn for the optional web view.") from exc
    uvicorn.run(application, host="127.0.0.1", port=8000, access_log=False)
